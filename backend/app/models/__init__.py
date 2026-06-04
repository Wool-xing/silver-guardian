import uuid
from datetime import datetime, timezone, date

from sqlalchemy import String, Float, Boolean, Text, ForeignKey, DateTime, JSON, Integer, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    phone: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, default=None)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")
    locale: Mapped[str] = mapped_column(String(10), default="en")
    preferred_currency: Mapped[str] = mapped_column(String(10), default="CNY")
    google_id: Mapped[str | None] = mapped_column(String(100), nullable=True, unique=True)
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    email_verify_token: Mapped[str | None] = mapped_column(String(128), nullable=True)

    guardians: Mapped[list["GuardianElder"]] = relationship(back_populates="guardian", foreign_keys="GuardianElder.guardian_id")


class Elder(Base):
    __tablename__ = "elders"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    phone: Mapped[str] = mapped_column(String(20), nullable=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    birthday: Mapped[date] = mapped_column(Date, nullable=True)
    address: Mapped[str] = mapped_column(Text, nullable=True)
    wechat_union_id: Mapped[str] = mapped_column(String(64), nullable=True)
    emergency_contacts: Mapped[dict] = mapped_column(JSON, nullable=True)
    medical_notes: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    guardians: Mapped[list["GuardianElder"]] = relationship(back_populates="elder", foreign_keys="GuardianElder.elder_id")
    activity_logs: Mapped[list["ActivityLog"]] = relationship(back_populates="elder")
    daily_briefs: Mapped[list["DailyBrief"]] = relationship(back_populates="elder")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="elder")
    medications: Mapped[list["Medication"]] = relationship(back_populates="elder")
    tasks: Mapped[list["Task"]] = relationship(back_populates="elder")


class GuardianElder(Base):
    __tablename__ = "guardian_elders"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    guardian_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    relation: Mapped[str] = mapped_column(String(50), nullable=True)  # son, daughter, spouse, etc.
    permissions: Mapped[dict] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    guardian: Mapped["User"] = relationship(back_populates="guardians")
    elder: Mapped["Elder"] = relationship(back_populates="guardians")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    record_type: Mapped[str] = mapped_column(String(50), nullable=False)  # steps, location, call, sms, app_usage
    data: Mapped[dict] = mapped_column(JSON, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    elder: Mapped["Elder"] = relationship(back_populates="activity_logs")


class DailyBrief(Base):
    __tablename__ = "daily_briefs"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    brief_date: Mapped[date] = mapped_column(Date, nullable=False)
    steps: Mapped[int] = mapped_column(Integer, default=0)
    locations: Mapped[dict] = mapped_column(JSON, nullable=True)  # [{name, lat, lng, duration}]
    events: Mapped[dict] = mapped_column(JSON, nullable=True)  # [{type, description, time}]
    ai_summary: Mapped[str] = mapped_column(Text, nullable=True)
    anomaly_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    elder: Mapped["Elder"] = relationship(back_populates="daily_briefs")


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)  # fraud, fall, inactive, geo_leave, medication_miss
    severity: Mapped[str] = mapped_column(String(20), default="medium")  # low, medium, high, critical
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    resolved_by: Mapped[str] = mapped_column(UUID(as_uuid=False), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    elder: Mapped["Elder"] = relationship(back_populates="alerts")


class Medication(Base):
    __tablename__ = "medications"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    drug_name: Mapped[str] = mapped_column(String(255), nullable=False)
    dosage: Mapped[str] = mapped_column(String(100), nullable=True)  # e.g. "1片", "5ml"
    frequency: Mapped[str] = mapped_column(String(50), nullable=True)  # daily, twice_daily, weekly
    reminder_times: Mapped[dict] = mapped_column(JSON, nullable=True)  # ["08:00", "20:00"]
    start_date: Mapped[date] = mapped_column(Date, nullable=True)
    end_date: Mapped[date] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    elder: Mapped["Elder"] = relationship(back_populates="medications")
    logs: Mapped[list["MedicationLog"]] = relationship(back_populates="medication")


class MedicationLog(Base):
    __tablename__ = "medication_logs"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    medication_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("medications.id"), nullable=False, index=True)
    taken_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    confirmed_by: Mapped[str] = mapped_column(String(100), nullable=True)  # elder, guardian, auto

    medication: Mapped["Medication"] = relationship(back_populates="logs")


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    guardian_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    task_type: Mapped[str] = mapped_column(String(50), nullable=False)  # shopping, hospital_reg, payment, inquiry
    task_data: Mapped[dict] = mapped_column(JSON, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending, in_progress, done
    result_summary: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    elder: Mapped["Elder"] = relationship(back_populates="tasks")


class GeoFence(Base):
    __tablename__ = "geo_fences"
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)  # "家", "社区活动中心"
    center_lat: Mapped[float] = mapped_column(Float, nullable=False)
    center_lng: Mapped[float] = mapped_column(Float, nullable=False)
    radius_meters: Mapped[int] = mapped_column(Integer, default=500)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class GeoFenceLog(Base):
    __tablename__ = "geo_fence_logs"
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    fence_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("geo_fences.id"), nullable=False)
    event_type: Mapped[str] = mapped_column(String(20), nullable=False)  # enter, exit
    lat: Mapped[float] = mapped_column(Float, nullable=True)
    lng: Mapped[float] = mapped_column(Float, nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class HealthVital(Base):
    __tablename__ = "health_vitals"
    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    elder_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("elders.id"), nullable=False, index=True)
    vital_type: Mapped[str] = mapped_column(String(50), nullable=False)  # blood_pressure, blood_sugar, weight, heart_rate, temperature
    value: Mapped[str] = mapped_column(String(50), nullable=False)  # "120/80" for BP, "6.2" for sugar, "68.5" for weight
    unit: Mapped[str] = mapped_column(String(20), nullable=True)  # mmHg, mmol/L, kg, bpm, °C
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    recorded_by: Mapped[str] = mapped_column(String(100), nullable=True)  # "elder", "guardian", "device"
