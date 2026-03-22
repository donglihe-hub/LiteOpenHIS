from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Patient
from app.schemas import PatientCreate, PatientOut

router = APIRouter(prefix='/patients', tags=['patients'])


@router.get('', response_model=list[PatientOut])
def list_patients(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    return db.scalars(select(Patient).order_by(Patient.id.desc())).all()


@router.post('', response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    exists = db.scalar(select(Patient).where(Patient.mrn == payload.mrn))
    if exists:
        raise HTTPException(status_code=400, detail='MRN already exists')

    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient
