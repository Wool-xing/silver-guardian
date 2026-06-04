"""Pydantic response schemas for OpenAPI documentation."""
from datetime import datetime
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    database: str
    version: str


class AIHealthResponse(BaseModel):
    ai_available: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    phone: str | None = None
    full_name: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class ElderOut(BaseModel):
    id: str
    name: str
    phone: str | None = None
    address: str | None = None
    emergency_contacts: dict | None = None
    medical_notes: str | None = None

    model_config = {"from_attributes": True}


class ActivityOut(BaseModel):
    id: str
    elder_id: str
    record_type: str
    data: dict | None = None
    recorded_at: datetime | None = None

    model_config = {"from_attributes": True}


class AlertOut(BaseModel):
    id: str
    elder_id: str
    alert_type: str
    severity: str
    title: str
    description: str | None = None
    is_resolved: bool

    model_config = {"from_attributes": True}


class MedicationOut(BaseModel):
    id: str
    drug_name: str
    dosage: str | None = None
    frequency: str | None = None
    reminder_times: dict | None = None

    model_config = {"from_attributes": True}


class TaskOut(BaseModel):
    id: str
    elder_id: str
    task_type: str
    task_data: dict | None = None
    status: str
    result_summary: str | None = None

    model_config = {"from_attributes": True}


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    pages: int


class OkResponse(BaseModel):
    ok: bool = True


class ErrorResponse(BaseModel):
    detail: str
    type: str | None = None
