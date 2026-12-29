from datetime import UTC, datetime

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import delete, select, text, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import Principal, get_current_principal, require_group
from app.config import get_settings
from app.database import get_db
from app.models import (
    Booking,
    BookingEvent,
    ProviderArea,
    ProviderProfile,
    ProviderSkill,
    Service,
    ServiceCategory,
)
from app.schemas import (
    AvailableBookingOut,
    BookingCreate,
    BookingOut,
    ProviderProfileInput,
    ProviderProfileOut,
    ServiceCategoryOut,
    ServiceOut,
)
from app.timeutil import india_today

settings = get_settings()
app = FastAPI(title="KaamSetu API", version="0.1.0")
if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT"],
        allow_headers=["Authorization", "Content-Type"],
    )


@app.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database is unavailable.") from None
    return {"status": "ok"}


@app.get("/v1/service-categories", response_model=list[ServiceCategoryOut])
def list_categories(db: Session = Depends(get_db)) -> list[ServiceCategory]:
    return list(
        db.scalars(
            select(ServiceCategory)
            .where(ServiceCategory.is_active.is_(True))
            .order_by(ServiceCategory.sort_order, ServiceCategory.name)
        )
    )


@app.get("/v1/services", response_model=list[ServiceOut])
def list_services(
    category_id: str | None = Query(default=None, max_length=60),
    db: Session = Depends(get_db),
) -> list[Service]:
    query = select(Service).join(ServiceCategory).where(
        Service.is_active.is_(True), ServiceCategory.is_active.is_(True)
    )
    if category_id:
        query = query.where(Service.category_id == category_id)
    return list(db.scalars(query.order_by(ServiceCategory.sort_order, Service.sort_order, Service.name)))


@app.post("/v1/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> Booking:
    service = db.get(Service, payload.service_id)
    if not service or not service.is_active:
        raise HTTPException(status_code=404, detail="Service not found.")
    category = db.get(ServiceCategory, service.category_id)
    if not category or not category.is_active:
        raise HTTPException(status_code=404, detail="Service not found.")

    booking = Booking(
        customer_sub=principal.sub,
        service_id=service.id,
        booking_type="event" if category.id == "events" else "home",
        customer_name=payload.customer_name,
        customer_phone=payload.customer_phone,
        address=payload.address,
        city=payload.city,
        pincode=payload.pincode,
        scheduled_date=payload.scheduled_date,
        time_slot=payload.time_slot,
        details=payload.details,
        budget=payload.budget,
        status="requested",
    )
    db.add(booking)
    db.flush()
    db.add(
        BookingEvent(
            booking_id=booking.id,
            actor_sub=principal.sub,
            from_status=None,
            to_status="requested",
        )
    )
    db.commit()
    db.refresh(booking)
    return booking


@app.get("/v1/bookings", response_model=list[BookingOut])
def list_customer_bookings(
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> list[Booking]:
    return list(
        db.scalars(
            select(Booking)
            .where(Booking.customer_sub == principal.sub)
            .order_by(Booking.created_at.desc())
            .limit(100)
        )
    )


@app.post("/v1/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: str,
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> Booking:
    booking = db.scalar(
        select(Booking)
        .where(Booking.id == booking_id, Booking.customer_sub == principal.sub)
        .with_for_update()
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")
    if booking.status not in {"requested", "accepted"}:
        raise HTTPException(status_code=409, detail="This booking can no longer be cancelled.")
    booking.provider_sub = None
    _change_status(db, booking, principal.sub, "cancelled")
    return booking


@app.put("/v1/providers/me", response_model=ProviderProfileOut)
def save_provider_profile(
    payload: ProviderProfileInput,
    principal: Principal = Depends(require_group("KaamSetuProvider")),
    db: Session = Depends(get_db),
) -> ProviderProfile:
    services = list(
        db.scalars(
            select(Service).where(
                Service.id.in_(payload.service_ids), Service.is_active.is_(True)
            )
        )
    )
    if len(services) != len(payload.service_ids):
        raise HTTPException(status_code=422, detail="One or more selected services are unavailable.")

    profile = db.scalar(
        select(ProviderProfile).where(ProviderProfile.user_sub == principal.sub).with_for_update()
    )
    if profile is None:
        profile = ProviderProfile(
            user_sub=principal.sub,
            display_name=payload.display_name,
            experience_years=payload.experience_years,
            status="pending",
        )
        db.add(profile)
        db.flush()
    else:
        changed = (
            profile.display_name != payload.display_name
            or profile.experience_years != payload.experience_years
            or set(db.scalars(select(ProviderSkill.service_id).where(
                ProviderSkill.provider_sub == principal.sub
            ))) != set(payload.service_ids)
            or set(db.scalars(select(ProviderArea.pincode).where(
                ProviderArea.provider_sub == principal.sub
            ))) != set(payload.pincodes)
        )
        profile.display_name = payload.display_name
        profile.experience_years = payload.experience_years
        if changed:
            profile.status = "pending"
            profile.approved_by = None
            profile.approved_at = None
            db.execute(delete(ProviderSkill).where(ProviderSkill.provider_sub == principal.sub))
            db.execute(delete(ProviderArea).where(ProviderArea.provider_sub == principal.sub))
            db.flush()

    existing_skills = set(
        db.scalars(select(ProviderSkill.service_id).where(ProviderSkill.provider_sub == principal.sub))
    )
    existing_areas = set(
        db.scalars(select(ProviderArea.pincode).where(ProviderArea.provider_sub == principal.sub))
    )
    for service_id in set(payload.service_ids) - existing_skills:
        db.add(ProviderSkill(provider_sub=principal.sub, service_id=service_id))
    for pincode in set(payload.pincodes) - existing_areas:
        db.add(ProviderArea(provider_sub=principal.sub, pincode=pincode))

    db.commit()
    db.refresh(profile)
    return profile


@app.post("/v1/admin/providers/{provider_sub}/approve", response_model=ProviderProfileOut)
def approve_provider(
    provider_sub: str,
    principal: Principal = Depends(require_group("KaamSetuAdmin")),
    db: Session = Depends(get_db),
) -> ProviderProfile:
    profile = db.scalar(
        select(ProviderProfile).where(ProviderProfile.user_sub == provider_sub).with_for_update()
    )
    if not profile:
        raise HTTPException(status_code=404, detail="Provider profile not found.")
    has_skill = db.scalar(
        select(ProviderSkill.provider_sub).where(ProviderSkill.provider_sub == provider_sub).limit(1)
    )
    has_area = db.scalar(
        select(ProviderArea.provider_sub).where(ProviderArea.provider_sub == provider_sub).limit(1)
    )
    if not has_skill or not has_area:
        raise HTTPException(status_code=409, detail="Provider must submit skills and service areas first.")
    profile.status = "approved"
    profile.approved_by = principal.sub
    profile.approved_at = datetime.now(UTC)
    db.commit()
    db.refresh(profile)
    return profile


@app.get("/v1/providers/me/bookings/available", response_model=list[AvailableBookingOut])
def list_available_bookings(
    principal: Principal = Depends(require_group("KaamSetuProvider")),
    db: Session = Depends(get_db),
) -> list[Booking]:
    _require_approved_provider(db, principal.sub)
    query = (
        select(Booking)
        .join(ProviderSkill, ProviderSkill.service_id == Booking.service_id)
        .join(ProviderArea, ProviderArea.pincode == Booking.pincode)
        .where(
            ProviderSkill.provider_sub == principal.sub,
            ProviderArea.provider_sub == principal.sub,
            Booking.status == "requested",
            Booking.provider_sub.is_(None),
            Booking.scheduled_date >= india_today(),
        )
        .order_by(Booking.scheduled_date, Booking.created_at)
        .limit(100)
    )
    return list(db.scalars(query))


@app.post("/v1/providers/me/bookings/{booking_id}/accept", response_model=BookingOut)
def accept_booking(
    booking_id: str,
    principal: Principal = Depends(require_group("KaamSetuProvider")),
    db: Session = Depends(get_db),
) -> Booking:
    _require_approved_provider(db, principal.sub)
    matching_service = select(ProviderSkill.service_id).where(
        ProviderSkill.provider_sub == principal.sub
    )
    matching_area = select(ProviderArea.pincode).where(ProviderArea.provider_sub == principal.sub)
    result = db.execute(
        update(Booking)
        .where(
            Booking.id == booking_id,
            Booking.status == "requested",
            Booking.provider_sub.is_(None),
            Booking.service_id.in_(matching_service),
            Booking.pincode.in_(matching_area),
        )
        .values(provider_sub=principal.sub, status="accepted", updated_at=datetime.now(UTC))
    )
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="Booking is no longer available for this provider.")
    booking = db.get(Booking, booking_id)
    db.add(
        BookingEvent(
            booking_id=booking.id,
            actor_sub=principal.sub,
            from_status="requested",
            to_status="accepted",
        )
    )
    db.commit()
    db.refresh(booking)
    return booking


@app.get("/v1/providers/me/bookings", response_model=list[BookingOut])
def list_assigned_bookings(
    principal: Principal = Depends(require_group("KaamSetuProvider")),
    db: Session = Depends(get_db),
) -> list[Booking]:
    _require_approved_provider(db, principal.sub)
    return list(
        db.scalars(
            select(Booking)
            .where(Booking.provider_sub == principal.sub)
            .order_by(Booking.scheduled_date, Booking.created_at)
            .limit(100)
        )
    )


@app.post("/v1/providers/me/bookings/{booking_id}/start", response_model=BookingOut)
def start_booking(
    booking_id: str,
    principal: Principal = Depends(require_group("KaamSetuProvider")),
    db: Session = Depends(get_db),
) -> Booking:
    return _transition_assigned_booking(
        booking_id, principal, db, expected="accepted", target="in_progress"
    )


@app.post("/v1/providers/me/bookings/{booking_id}/complete", response_model=BookingOut)
def complete_booking(
    booking_id: str,
    principal: Principal = Depends(require_group("KaamSetuProvider")),
    db: Session = Depends(get_db),
) -> Booking:
    return _transition_assigned_booking(
        booking_id, principal, db, expected="in_progress", target="completed"
    )


def _require_approved_provider(db: Session, provider_sub: str) -> ProviderProfile:
    profile = db.get(ProviderProfile, provider_sub)
    if not profile or profile.status != "approved":
        raise HTTPException(status_code=403, detail="Provider profile is not approved.")
    return profile


def _transition_assigned_booking(
    booking_id: str,
    principal: Principal,
    db: Session,
    expected: str,
    target: str,
) -> Booking:
    _require_approved_provider(db, principal.sub)
    booking = db.scalar(
        select(Booking).where(
            Booking.id == booking_id,
            Booking.provider_sub == principal.sub,
            Booking.status == expected,
        ).with_for_update()
    )
    if not booking:
        raise HTTPException(status_code=409, detail="Booking cannot move to that status.")
    _change_status(db, booking, principal.sub, target)
    return booking


def _change_status(db: Session, booking: Booking, actor_sub: str, target: str) -> None:
    previous = booking.status
    booking.status = target
    booking.updated_at = datetime.now(UTC)
    db.add(
        BookingEvent(
            booking_id=booking.id,
            actor_sub=actor_sub,
            from_status=previous,
            to_status=target,
        )
    )
    db.commit()
    db.refresh(booking)
