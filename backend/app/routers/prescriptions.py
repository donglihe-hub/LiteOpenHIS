from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Prescription, PrescriptionItem, Visit, VisitStatus
from app.schemas import PrescriptionCreate, PrescriptionItemOut, PrescriptionOut

router = APIRouter(prefix='/prescriptions', tags=['prescriptions'])


def _to_prescription_out(db: Session, prescription: Prescription) -> PrescriptionOut:
    items = db.scalars(select(PrescriptionItem).where(PrescriptionItem.prescription_id == prescription.id)).all()
    return PrescriptionOut(
        id=prescription.id,
        visit_id=prescription.visit_id,
        created_at=prescription.created_at,
        items=[PrescriptionItemOut.model_validate(item) for item in items],
    )


@router.get('', response_model=list[PrescriptionOut])
def list_prescriptions(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    prescriptions = db.scalars(select(Prescription).order_by(Prescription.id.desc())).all()
    return [_to_prescription_out(db, p) for p in prescriptions]


@router.get('/{prescription_id}', response_model=PrescriptionOut)
def get_prescription(
    prescription_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'cashier', 'admin')),
):
    prescription = db.get(Prescription, prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail='Prescription not found')
    return _to_prescription_out(db, prescription)


@router.post('', response_model=PrescriptionOut, status_code=status.HTTP_201_CREATED)
def create_or_replace_prescription(
    payload: PrescriptionCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    if not payload.items:
        raise HTTPException(status_code=400, detail='Prescription items cannot be empty')

    visit = db.get(Visit, payload.visit_id)
    if not visit:
        raise HTTPException(status_code=404, detail='Visit not found')
    if visit.status == VisitStatus.paid:
        raise HTTPException(status_code=400, detail='Visit is already paid')

    prescription = db.scalar(select(Prescription).where(Prescription.visit_id == payload.visit_id))
    if not prescription:
        prescription = Prescription(visit_id=payload.visit_id)
        db.add(prescription)
        db.flush()
    else:
        db.execute(delete(PrescriptionItem).where(PrescriptionItem.prescription_id == prescription.id))

    for item in payload.items:
        db.add(
            PrescriptionItem(
                prescription_id=prescription.id,
                medication_name=item.medication_name,
                quantity=item.quantity,
                unit_price=Decimal(item.unit_price),
            )
        )

    visit.status = VisitStatus.prescribed
    db.commit()
    db.refresh(prescription)

    return _to_prescription_out(db, prescription)


@router.put('/{prescription_id}', response_model=PrescriptionOut)
def update_prescription(
    prescription_id: int,
    payload: PrescriptionCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    prescription = db.get(Prescription, prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail='Prescription not found')
    if prescription.visit_id != payload.visit_id:
        raise HTTPException(status_code=400, detail='visit_id does not match prescription')
    if not payload.items:
        raise HTTPException(status_code=400, detail='Prescription items cannot be empty')

    db.execute(delete(PrescriptionItem).where(PrescriptionItem.prescription_id == prescription.id))
    for item in payload.items:
        db.add(
            PrescriptionItem(
                prescription_id=prescription.id,
                medication_name=item.medication_name,
                quantity=item.quantity,
                unit_price=Decimal(item.unit_price),
            )
        )

    visit = db.get(Visit, prescription.visit_id)
    if visit and visit.status != VisitStatus.paid:
        visit.status = VisitStatus.prescribed
    db.commit()
    db.refresh(prescription)
    return _to_prescription_out(db, prescription)


@router.delete('/{prescription_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_prescription(
    prescription_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('doctor', 'admin')),
):
    prescription = db.get(Prescription, prescription_id)
    if not prescription:
        raise HTTPException(status_code=404, detail='Prescription not found')
    visit = db.get(Visit, prescription.visit_id)
    if visit and visit.status == VisitStatus.paid:
        raise HTTPException(status_code=400, detail='Cannot delete prescription after payment')

    db.execute(delete(PrescriptionItem).where(PrescriptionItem.prescription_id == prescription.id))
    db.delete(prescription)
    if visit and visit.status == VisitStatus.prescribed:
        visit.status = VisitStatus.in_consultation
    db.commit()
