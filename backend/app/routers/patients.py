from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Patient
from app.schemas import PatientCreate, PatientOut, PatientUpdate

router = APIRouter(prefix='/patients', tags=['patients'])


@router.get('', response_model=list[PatientOut])
def list_patients(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    return db.scalars(select(Patient).order_by(Patient.id.desc())).all()


@router.get('/{patient_id}', response_model=PatientOut)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail='Patient not found')
    return patient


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


@router.put('/{patient_id}', response_model=PatientOut)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail='Patient not found')

    exists = db.scalar(select(Patient).where(Patient.mrn == payload.mrn, Patient.id != patient_id))
    if exists:
        raise HTTPException(status_code=400, detail='MRN already exists')

    for field, value in payload.model_dump().items():
        setattr(patient, field, value)

    db.commit()
    db.refresh(patient)
    return patient


@router.delete('/{patient_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail='Patient not found')

    db.delete(patient)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail='Patient has related records and cannot be deleted') from exc
