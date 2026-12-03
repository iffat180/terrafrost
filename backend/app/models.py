from datetime import datetime, timezone

from sqlalchemy import Boolean, String, Float, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    phone: Mapped[str | None] = mapped_column(String, nullable=True)

    farms: Mapped[list["Farm"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Farm(Base):
    __tablename__ = "farms"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)

    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)

    elevation_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    slope_deg: Mapped[float | None] = mapped_column(Float, nullable=True)
    aspect_deg: Mapped[float | None] = mapped_column(Float, nullable=True)
    nlcd_class: Mapped[str | None] = mapped_column(String, nullable=True)

    frost_threshold_c: Mapped[float] = mapped_column(Float, default=0.0)  # temp at/below which we alert
    heat_threshold_c: Mapped[float] = mapped_column(Float, default=32.0)
    crop: Mapped[str | None] = mapped_column(String, nullable=True)
    alerts_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    owner: Mapped["User"] = relationship(back_populates="farms")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="farm", cascade="all, delete-orphan")


class Alert(Base):
    """One alert per farm, date and kind - the constraint stops duplicate sends."""

    __tablename__ = "alerts"
    __table_args__ = (UniqueConstraint("farm_id", "night", "kind", name="uq_alert_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), nullable=False)
    night: Mapped[str] = mapped_column(String, nullable=False)  # YYYY-MM-DD forecast date
    kind: Mapped[str] = mapped_column(String, nullable=False)  # frost | frost_live | heat
    message: Mapped[str] = mapped_column(String, nullable=False)
    delivery: Mapped[str] = mapped_column(String, nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    farm: Mapped["Farm"] = relationship(back_populates="alerts")
