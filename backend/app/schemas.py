from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import VisitStatus


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'
    username: str
    roles: list[str]


class LoginRequest(BaseModel):
    username: str
    password: str


class RoleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str


class RoleCreate(BaseModel):
    name: str
    description: str = ''


class RoleUpdate(BaseModel):
    name: str
    description: str = ''


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    roles: list[str]


class UserCreate(BaseModel):
    username: str
    full_name: str
    password: str
    roles: list[str] = Field(default_factory=list)


class UserUpdate(BaseModel):
    full_name: str
    password: str | None = None
    roles: list[str] = Field(default_factory=list)


class PatientCreate(BaseModel):
    mrn: str
    full_name: str
    gender: str
    birth_date: date
    phone: str = ''


class PatientUpdate(BaseModel):
    mrn: str
    full_name: str
    gender: str
    birth_date: date
    phone: str = ''


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    mrn: str
    full_name: str
    gender: str
    birth_date: date
    phone: str


class VisitCreate(BaseModel):
    patient_id: int
    department: str
    doctor_name: str
    chief_complaint: str = ''


class VisitUpdate(BaseModel):
    patient_id: int
    department: str
    doctor_name: str
    chief_complaint: str = ''
    status: VisitStatus


class VisitOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    department: str
    doctor_name: str
    chief_complaint: str
    status: VisitStatus
    registered_at: datetime


class DiagnosisCreate(BaseModel):
    diagnosis_text: str
    notes: str = ''


class DiagnosisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    visit_id: int
    diagnosis_text: str
    notes: str


class PrescriptionItemCreate(BaseModel):
    medication_name: str
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(gt=0)


class PrescriptionCreate(BaseModel):
    visit_id: int
    items: list[PrescriptionItemCreate]


class PrescriptionItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    prescription_id: int
    medication_name: str
    quantity: int
    unit_price: Decimal


class PrescriptionOut(BaseModel):
    id: int
    visit_id: int
    created_at: datetime
    items: list[PrescriptionItemOut]


class CheckoutRequest(BaseModel):
    visit_id: int
    payment_method: str = 'cash'


class ReceiptUpdate(BaseModel):
    payment_method: str = 'cash'


class ReceiptOut(BaseModel):
    invoice_id: int
    visit_id: int
    total_amount: Decimal
    paid_at: datetime
    items: list[dict]
    payments: list[dict]
