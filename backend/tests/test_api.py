from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.testclient import TestClient
from cryptography.hazmat.primitives.asymmetric import ec
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import Principal, get_current_principal
from app.database import Base, get_db
from app.main import app
from app.models import BookingEvent, Service, ServiceCategory
from app.timeutil import india_today


def test_auth_requires_a_bearer_token():
    with pytest.raises(HTTPException) as error:
        get_current_principal(None)
    assert error.value.status_code == 401


def test_auth_verifies_supabase_access_token_and_app_roles(monkeypatch):
    import app.auth as auth

    issuer = "https://test-project.supabase.co/auth/v1"
    signing_key = ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setattr(
        auth,
        "get_settings",
        lambda: SimpleNamespace(auth_issuer=issuer, supabase_jwt_audience="authenticated"),
    )
    monkeypatch.setattr(
        auth,
        "_jwks_client",
        lambda _issuer: SimpleNamespace(
            get_signing_key_from_jwt=lambda _token: SimpleNamespace(key=signing_key.public_key())
        ),
    )
    now = int(datetime.now(UTC).timestamp())
    token = jwt.encode(
        {
            "iss": issuer,
            "sub": "provider-1",
            "role": "authenticated",
            "aud": "authenticated",
            "app_metadata": {"roles": ["KaamSetuProvider"]},
            "iat": now,
            "exp": now + 300,
        },
        signing_key,
        algorithm="ES256",
    )

    principal = auth.get_current_principal(
        HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
    )
    assert principal.sub == "provider-1"
    assert principal.groups == frozenset({"KaamSetuProvider"})


@pytest.fixture
def api():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    with factory.begin() as db:
        db.add_all(
            [
                ServiceCategory(id="electrical", name="Electrician", icon="electrician"),
                ServiceCategory(id="events", name="Shaadi & Events", icon="spark"),
            ]
        )
        db.add_all(
            [
                Service(
                    id="electrician",
                    category_id="electrical",
                    name="Electrician visit",
                    icon="electrician",
                    description="Electrical repairs",
                ),
                Service(
                    id="mehndi",
                    category_id="events",
                    name="Mehndi artist",
                    icon="mehndi",
                    description="Wedding mehndi",
                ),
            ]
        )

    actor = {"principal": Principal("customer-1", frozenset())}

    def override_db():
        with factory() as db:
            yield db

    def override_principal():
        return actor["principal"]

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_principal] = override_principal
    try:
        with TestClient(app) as client:
            yield client, actor, factory
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def booking_payload(**overrides):
    return {
        "service_id": "electrician",
        "customer_name": "Test Customer",
        "customer_phone": "9876543210",
        "address": "12 Test Street",
        "city": "Gaya",
        "pincode": "823001",
        "scheduled_date": (india_today() + timedelta(days=1)).isoformat(),
        "time_slot": "morning",
        "details": "Fan is not working",
        **overrides,
    }


def test_customer_can_create_view_and_cancel_booking(api):
    client, actor, factory = api

    assert client.get("/v1/services").status_code == 200
    response = client.post("/v1/bookings", json=booking_payload())
    assert response.status_code == 201
    booking = response.json()
    assert booking["status"] == "requested"
    assert booking["customer_phone"] == "9876543210"

    assert client.get("/v1/bookings").json()[0]["id"] == booking["id"]
    assert client.post(f"/v1/bookings/{booking['id']}/cancel").json()["status"] == "cancelled"
    assert client.post(f"/v1/bookings/{booking['id']}/cancel").status_code == 409

    actor["principal"] = Principal("another-customer", frozenset())
    assert client.get("/v1/bookings").json() == []
    assert client.post(f"/v1/bookings/{booking['id']}/cancel").status_code == 404

    with factory() as db:
        events = list(db.scalars(select(BookingEvent).where(BookingEvent.booking_id == booking["id"])))
    assert [event.to_status for event in events] == ["requested", "cancelled"]


def test_provider_can_claim_matching_job_and_complete_it(api):
    client, actor, _factory = api
    actor["principal"] = Principal("provider-1", frozenset({"KaamSetuProvider"}))
    profile = client.put(
        "/v1/providers/me",
        json={
            "display_name": "Test Electrician",
            "experience_years": 4,
            "service_ids": ["electrician"],
            "pincodes": ["823001"],
        },
    )
    assert profile.status_code == 200
    assert profile.json()["status"] == "pending"
    assert client.get("/v1/providers/me/bookings/available").status_code == 403

    actor["principal"] = Principal("admin-1", frozenset({"KaamSetuAdmin"}))
    assert client.post("/v1/admin/providers/provider-1/approve").json()["status"] == "approved"

    actor["principal"] = Principal("customer-1", frozenset())
    created = client.post("/v1/bookings", json=booking_payload())
    assert created.status_code == 201
    booking_id = created.json()["id"]

    actor["principal"] = Principal("provider-1", frozenset({"KaamSetuProvider"}))
    available = client.get("/v1/providers/me/bookings/available").json()
    assert len(available) == 1
    assert "address" not in available[0]
    assert "customer_phone" not in available[0]
    assert "details" not in available[0]

    accepted = client.post(f"/v1/providers/me/bookings/{booking_id}/accept")
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "accepted"
    assert accepted.json()["address"] == "12 Test Street"

    assert client.post(f"/v1/providers/me/bookings/{booking_id}/start").json()["status"] == "in_progress"
    assert client.post(f"/v1/providers/me/bookings/{booking_id}/complete").json()["status"] == "completed"

    actor["principal"] = Principal("customer-1", frozenset())
    assert client.post(f"/v1/bookings/{booking_id}/cancel").status_code == 409

    second_booking = client.post("/v1/bookings", json=booking_payload())
    second_id = second_booking.json()["id"]
    actor["principal"] = Principal("provider-1", frozenset({"KaamSetuProvider"}))
    assert client.post(f"/v1/providers/me/bookings/{second_id}/accept").status_code == 200
    actor["principal"] = Principal("customer-1", frozenset())
    cancelled = client.post(f"/v1/bookings/{second_id}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["provider_sub"] is None
    actor["principal"] = Principal("provider-1", frozenset({"KaamSetuProvider"}))
    assigned = client.get("/v1/providers/me/bookings").json()
    assert [item["id"] for item in assigned] == [booking_id]


def test_booking_rejects_invalid_phone_and_past_date(api):
    client, _actor, _factory = api

    bad_phone = client.post("/v1/bookings", json=booking_payload(customer_phone="123"))
    assert bad_phone.status_code == 422

    past_date = client.post(
        "/v1/bookings",
        json=booking_payload(scheduled_date=(india_today() - timedelta(days=1)).isoformat()),
    )
    assert past_date.status_code == 422


def test_event_vendor_booking_is_marked_as_event(api):
    client, _actor, _factory = api

    response = client.post("/v1/bookings", json=booking_payload(service_id="mehndi"))
    assert response.status_code == 201
    assert response.json()["booking_type"] == "event"
