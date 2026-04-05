from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from app.models.models import RecordType

# ─── User Schemas ───────────────────────────────

class UserCreate(BaseModel):
    name: str
    role: str
    status: str = "active"

    @validator("role")
    def role_must_be_valid(cls, v):
        if v not in ["viewer", "analyst", "admin"]:
            raise ValueError("Role must be viewer, analyst or admin")
        return v

    @validator("status")
    def status_must_be_valid(cls, v):
        if v not in ["active", "inactive"]:
            raise ValueError("Status must be active or inactive")
        return v

class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None

    @validator("role")
    def role_must_be_valid(cls, v):
        if v is not None and v not in ["viewer", "analyst", "admin"]:
            raise ValueError("Role must be viewer, analyst or admin")
        return v

    @validator("status")
    def status_must_be_valid(cls, v):
        if v is not None and v not in ["active", "inactive"]:
            raise ValueError("Status must be active or inactive")
        return v

class UserResponse(BaseModel):
    id: int
    name: str
    role: str
    status: str

    class Config:
        from_attributes = True


# ─── Record Schemas ──────────────────────────────

class RecordCreate(BaseModel):
    amount: float
    type: RecordType
    category: str
    date: datetime
    notes: Optional[str] = None

    @validator("amount")
    def amount_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        return v

class RecordUpdate(BaseModel):
    amount: Optional[float] = None
    type: Optional[RecordType] = None
    category: Optional[str] = None
    date: Optional[datetime] = None
    notes: Optional[str] = None

class RecordResponse(BaseModel):
    id: int
    amount: float
    type: RecordType
    category: str
    date: datetime
    notes: Optional[str]
    user_id: int

    class Config:
        from_attributes = True