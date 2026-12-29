"""Initial KaamSetu schema.

Revision ID: 0001_initial
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "service_categories",
        sa.Column("id", sa.String(60), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("icon", sa.String(40), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
    )
    op.create_table(
        "services",
        sa.Column("id", sa.String(80), primary_key=True),
        sa.Column("category_id", sa.String(60), sa.ForeignKey("service_categories.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("icon", sa.String(40), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("pricing_model", sa.String(24), nullable=False),
        sa.Column("starting_price_paise", sa.Integer()),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.CheckConstraint("pricing_model IN ('quote', 'fixed', 'starting_at')", name="ck_services_pricing_model"),
        sa.CheckConstraint("starting_price_paise IS NULL OR starting_price_paise >= 0", name="ck_services_starting_price"),
    )
    op.create_index("ix_services_category_id", "services", ["category_id"])
    op.create_table(
        "provider_profiles",
        sa.Column("user_sub", sa.String(160), primary_key=True),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("experience_years", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("approved_by", sa.String(160)),
        sa.Column("approved_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("experience_years BETWEEN 0 AND 60", name="ck_provider_experience"),
        sa.CheckConstraint("status IN ('pending', 'approved')", name="ck_provider_status"),
    )
    op.create_table(
        "provider_skills",
        sa.Column("provider_sub", sa.String(160), sa.ForeignKey("provider_profiles.user_sub", ondelete="CASCADE"), primary_key=True),
        sa.Column("service_id", sa.String(80), sa.ForeignKey("services.id", ondelete="RESTRICT"), primary_key=True),
    )
    op.create_table(
        "provider_areas",
        sa.Column("provider_sub", sa.String(160), sa.ForeignKey("provider_profiles.user_sub", ondelete="CASCADE"), primary_key=True),
        sa.Column("pincode", sa.String(6), primary_key=True),
        sa.CheckConstraint("length(pincode) = 6", name="ck_provider_area_pincode"),
    )
    op.create_table(
        "bookings",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("customer_sub", sa.String(160), nullable=False),
        sa.Column("provider_sub", sa.String(160), sa.ForeignKey("provider_profiles.user_sub", ondelete="RESTRICT")),
        sa.Column("service_id", sa.String(80), sa.ForeignKey("services.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("booking_type", sa.String(12), nullable=False),
        sa.Column("customer_name", sa.String(120), nullable=False),
        sa.Column("customer_phone", sa.String(10), nullable=False),
        sa.Column("address", sa.String(500), nullable=False),
        sa.Column("city", sa.String(120), nullable=False),
        sa.Column("pincode", sa.String(6), nullable=False),
        sa.Column("scheduled_date", sa.Date(), nullable=False),
        sa.Column("time_slot", sa.String(20), nullable=False),
        sa.Column("details", sa.Text()),
        sa.Column("budget", sa.String(80)),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("booking_type IN ('home', 'event')", name="ck_booking_type"),
        sa.CheckConstraint("time_slot IN ('morning', 'afternoon', 'evening')", name="ck_booking_time_slot"),
        sa.CheckConstraint("status IN ('requested', 'accepted', 'in_progress', 'completed', 'cancelled')", name="ck_booking_status"),
        sa.CheckConstraint("length(customer_phone) = 10", name="ck_booking_phone"),
        sa.CheckConstraint("length(pincode) = 6", name="ck_booking_pincode"),
    )
    op.create_index("ix_bookings_customer_sub", "bookings", ["customer_sub"])
    op.create_index("ix_bookings_provider_sub", "bookings", ["provider_sub"])
    op.create_index("ix_bookings_service_id", "bookings", ["service_id"])
    op.create_index("ix_bookings_open_service_area", "bookings", ["status", "service_id", "pincode", "scheduled_date"])
    op.create_table(
        "booking_events",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("booking_id", sa.String(36), sa.ForeignKey("bookings.id", ondelete="CASCADE"), nullable=False),
        sa.Column("actor_sub", sa.String(160), nullable=False),
        sa.Column("from_status", sa.String(20)),
        sa.Column("to_status", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_booking_events_booking_id", "booking_events", ["booking_id"])


def downgrade() -> None:
    op.drop_index("ix_booking_events_booking_id", table_name="booking_events")
    op.drop_table("booking_events")
    op.drop_index("ix_bookings_open_service_area", table_name="bookings")
    op.drop_index("ix_bookings_service_id", table_name="bookings")
    op.drop_index("ix_bookings_provider_sub", table_name="bookings")
    op.drop_index("ix_bookings_customer_sub", table_name="bookings")
    op.drop_table("bookings")
    op.drop_table("provider_areas")
    op.drop_table("provider_skills")
    op.drop_table("provider_profiles")
    op.drop_index("ix_services_category_id", table_name="services")
    op.drop_table("services")
    op.drop_table("service_categories")
