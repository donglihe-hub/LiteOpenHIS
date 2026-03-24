from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Diagnosis, Patient, Visit, VisitStatus
from app.schemas import DiagnosisCreate, DiagnosisOut, VisitCreate, VisitOut, VisitUpdate

router = APIRouter(prefix='/visits', tags=['visits'])


@router.get('', response_model=list[VisitOut])
def list_visits(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    return db.scalars(select(Visit).order_by(Visit.id.desc())).all()


@router.get('/{visit_id}', response_model=VisitOut)
def get_visit(
    visit_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    visit = db.get(Visit, visit_id)
    if not visit:
        raise HTTPException(status_code=404, detail='Visit not found')
    return visit


@router.post('', response_model=VisitOut, status_code=status.HTTP_201_CREATED)
def create_visit(
    payload: VisitCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    patient = db.get(Patient, payload.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail='Patient not found')

    visit = Visit(**payload.model_dump(), status=VisitStatus.registered)
    db.add(visit)
    db.commit()
    db.refresh(visit)
    return visit


@router.put('/{visit_id}', response_model=VisitOut)
def update_visit(
    visit_id: int,
    payload: VisitUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    visit = db.get(Visit, visit_id)
    if not visit:
        raise HTTPException(status_code=404, detail='Visit not found')
    patient = db.get(Patient, payload.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail='Patient not found')

    for field, value in payload.model_dump().items():
        setattr(visit, field, value)
    db.commit()
    db.refresh(visit)
    return visit


@router.delete('/{visit_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_visit(
    visit_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    visit = db.get(Visit, visit_id)
    if not visit:
        raise HTTPException(status_code=404, detail='Visit not found')

    db.delete(visit)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail='Visit has related records and cannot be deleted') from exc


@router.get('/{visit_id}/diagnosis', response_model=DiagnosisOut)
def get_diagnosis(
    visit_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    diagnosis = db.scalar(select(Diagnosis).where(Diagnosis.visit_id == visit_id))
    if not diagnosis:
        raise HTTPException(status_code=404, detail='Diagnosis not found')
    return diagnosis


@router.post('/{visit_id}/diagnosis', response_model=DiagnosisOut)
def upsert_diagnosis(
    visit_id: int,
    payload: DiagnosisCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    visit = db.get(Visit, visit_id)
    if not visit:
        raise HTTPException(status_code=404, detail='Visit not found')
    if visit.status not in {VisitStatus.registered, VisitStatus.in_consultation}:
        raise HTTPException(status_code=400, detail='Visit status does not allow diagnosis')

    visit.status = VisitStatus.in_consultation
    diagnosis = db.scalar(select(Diagnosis).where(Diagnosis.visit_id == visit_id))
    if diagnosis:
        diagnosis.diagnosis_text = payload.diagnosis_text
        diagnosis.notes = payload.notes
    else:
        diagnosis = Diagnosis(visit_id=visit_id, **payload.model_dump())
        db.add(diagnosis)

    db.commit()
    db.refresh(diagnosis)
    return diagnosis


@router.put('/{visit_id}/diagnosis', response_model=DiagnosisOut)
def update_diagnosis(
    visit_id: int,
    payload: DiagnosisCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    diagnosis = db.scalar(select(Diagnosis).where(Diagnosis.visit_id == visit_id))
    if not diagnosis:
        raise HTTPException(status_code=404, detail='Diagnosis not found')
    diagnosis.diagnosis_text = payload.diagnosis_text
    diagnosis.notes = payload.notes
    db.commit()
    db.refresh(diagnosis)
    return diagnosis


@router.delete('/{visit_id}/diagnosis', status_code=status.HTTP_204_NO_CONTENT)
def delete_diagnosis(
    visit_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    diagnosis = db.scalar(select(Diagnosis).where(Diagnosis.visit_id == visit_id))
    if not diagnosis:
        raise HTTPException(status_code=404, detail='Diagnosis not found')
    db.delete(diagnosis)
    visit = db.get(Visit, visit_id)
    if visit and visit.status == VisitStatus.in_consultation:
        visit.status = VisitStatus.registered
    db.commit()
