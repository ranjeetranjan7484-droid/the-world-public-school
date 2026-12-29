from datetime import date, datetime
from uuid import uuid4

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ServiceCategory(Base):
    __tablename__ = "service_categories"

    id: Mapped[str] = mapped_column(String(60), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    icon: Mapped[str] = mapped_column(String(40), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)


class Service(Base):
    __tablename__ = "services"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    category_id: Mapped[str] = mapped_column(
        ForeignKey("service_categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    icon: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    pricing_model: Mapped[str] = mapped_column(String(24), nullable=False, default="quote")
    starting_price_paise: Mapped[int | None] = mapped_column(Integer)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(nullable=False, default=True)

    __table_args__ = (
        CheckConstraint(
            "pricing_model IN ('quote', 'fixed', 'starting_at')", name="ck_services_pricing_model"
        ),
        CheckConstraint(
            "starting_price_paise IS NULL OR starting_price_paise >= 0",
            name="ck_services_starting_price",
        ),
    )


class ProviderProfile(Base):
    __tablename__ = "provider_profiles"

    user_sub: Mapped[str] = mapped_column(String(160), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    experience_years: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    approved_by: Mapped[str | None] = mapped_column(String(160))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("experience_years BETWEEN 0 AND 60", name="ck_provider_experience"),
        CheckConstraint("status IN ('pending', 'approved')", name="ck_provider_status"),
    )


class ProviderSkill(Base):
    __tablename__ = "provider_skills"

    provider_sub: Mapped[str] = mapped_column(
        ForeignKey("provider_profiles.user_sub", ondelete="CASCADE"), primary_key=True
    )
    service_id: Mapped[str] = mapped_column(
        ForeignKey("services.id", ondelete="RESTRICT"), primary_key=True
    )


class ProviderArea(Base):
    __tablename__ = "provider_areas"

    provider_sub: Mapped[str] = mapped_column(
        ForeignKey("provider_profiles.user_sub", ondelete="CASCADE"), primary_key=True
    )
    pincode: Mapped[str] = mapped_column(String(6), primary_key=True)

    __table_args__ = (
        CheckConstraint("length(pincode) = 6", name="ck_provider_area_pincode"),
    )


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    customer_sub: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    provider_sub: Mapped[str | None] = mapped_column(
        ForeignKey("provider_profiles.user_sub", ondelete="RESTRICT"), index=True
    )
    service_id: Mapped[str] = mapped_column(
        ForeignKey("services.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    booking_type: Mapped[str] = mapped_column(String(12), nullable=False)
    customer_name: Mapped[str] = mapped_column(String(120), nullable=False)
    customer_phone: Mapped[str] = mapped_column(String(10), nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    city: Mapped[str] = mapped_column(String(120), nullable=False)
    pincode: Mapped[str] = mapped_column(String(6), nullable=False)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False)
    time_slot: Mapped[str] = mapped_column(String(20), nullable=False)
    details: Mapped[str | None] = mapped_column(Text)
    budget: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="requested")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("booking_type IN ('home', 'event')", name="ck_booking_type"),
        CheckConstraint(
            "time_slot IN ('morning', 'afternoon', 'evening')", name="ck_booking_time_slot"
        ),
        CheckConstraint(
            "status IN ('requested', 'accepted', 'in_progress', 'completed', 'cancelled')",
            name="ck_booking_status",
        ),
        CheckConstraint("length(customer_phone) = 10", name="ck_booking_phone"),
        CheckConstraint("length(pincode) = 6", name="ck_booking_pincode"),
        Index("ix_bookings_open_service_area", "status", "service_id", "pincode", "scheduled_date"),
    )


class BookingEvent(Base):
    __tablename__ = "booking_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    booking_id: Mapped[str] = mapped_column(
        ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    actor_sub: Mapped[str] = mapped_column(String(160), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(20))
    to_status: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
