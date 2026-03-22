from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Diagnosis, Patient, Visit, VisitStatus
from app.schemas import DiagnosisCreate, DiagnosisOut, VisitCreate, VisitOut

router = APIRouter(prefix='/visits', tags=['visits'])


@router.get('', response_model=list[VisitOut])
def list_visits(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    return db.scalars(select(Visit).order_by(Visit.id.desc())).all()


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
