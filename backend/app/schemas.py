from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.timeutil import india_today


class ServiceCategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    icon: str


class ServiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    category_id: str
    name: str
    icon: str
    description: str
    pricing_model: str
    starting_price_paise: int | None


class BookingCreate(BaseModel):
    service_id: str = Field(min_length=1, max_length=80)
    customer_name: str = Field(min_length=1, max_length=120)
    customer_phone: str = Field(pattern=r"^[6-9][0-9]{9}$")
    address: str = Field(min_length=4, max_length=500)
    city: str = Field(min_length=2, max_length=120)
    pincode: str = Field(pattern=r"^[1-9][0-9]{5}$")
    scheduled_date: date
    time_slot: Literal["morning", "afternoon", "evening"]
    details: str | None = Field(default=None, max_length=3000)
    budget: str | None = Field(default=None, max_length=80)

    @field_validator("scheduled_date")
    @classmethod
    def date_must_not_be_in_the_past(cls, value: date) -> date:
        if value < india_today():
            raise ValueError("Booking date cannot be in the past.")
        return value

    @field_validator("customer_name", "address", "city")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank.")
        return value


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    service_id: str
    booking_type: str
    customer_name: str
    customer_phone: str
    address: str
    city: str
    pincode: str
    scheduled_date: date
    time_slot: str
    details: str | None
    budget: str | None
    status: str
    provider_sub: str | None
    created_at: datetime
    updated_at: datetime


class AvailableBookingOut(BaseModel):
    id: str
    service_id: str
    booking_type: str
    city: str
    pincode: str
    scheduled_date: date
    time_slot: str
    budget: str | None
    status: str


class ProviderProfileInput(BaseModel):
    display_name: str = Field(min_length=2, max_length=120)
    experience_years: int = Field(ge=0, le=60)
    service_ids: list[str] = Field(min_length=1, max_length=30)
    pincodes: list[str] = Field(min_length=1, max_length=30)

    @field_validator("display_name")
    @classmethod
    def strip_display_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Display name cannot be blank.")
        return value

    @field_validator("service_ids")
    @classmethod
    def unique_services(cls, value: list[str]) -> list[str]:
        if len(set(value)) != len(value):
            raise ValueError("Duplicate service IDs are not allowed.")
        return value

    @field_validator("pincodes")
    @classmethod
    def validate_pincodes(cls, value: list[str]) -> list[str]:
        if any(len(pin) != 6 or not pin.isdigit() or pin.startswith("0") for pin in value):
            raise ValueError("Each service area must be a valid 6-digit pincode.")
        if len(set(value)) != len(value):
            raise ValueError("Duplicate pincodes are not allowed.")
        return value


class ProviderProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_sub: str
    display_name: str
    experience_years: int
    status: str
    approved_at: datetime | None
