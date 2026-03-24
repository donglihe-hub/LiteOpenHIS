from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_roles
from app.models import Invoice, InvoiceItem, Payment, Prescription, PrescriptionItem, Visit, VisitStatus
from app.schemas import CheckoutRequest, ReceiptOut, ReceiptUpdate

router = APIRouter(prefix='/billing', tags=['billing'])


def _to_receipt(db: Session, invoice: Invoice) -> ReceiptOut:
    items = db.scalars(select(InvoiceItem).where(InvoiceItem.invoice_id == invoice.id)).all()
    payments = db.scalars(select(Payment).where(Payment.invoice_id == invoice.id)).all()
    return ReceiptOut(
        invoice_id=invoice.id,
        visit_id=invoice.visit_id,
        total_amount=invoice.total_amount,
        paid_at=invoice.paid_at,
        items=[{'description': i.description, 'amount': i.amount} for i in items],
        payments=[{'method': p.method, 'amount': p.amount, 'paid_at': p.paid_at} for p in payments],
    )


@router.get('/receipts', response_model=list[ReceiptOut])
def list_receipts(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('cashier', 'doctor', 'admin')),
):
    invoices = db.scalars(select(Invoice).order_by(Invoice.id.desc())).all()
    return [_to_receipt(db, invoice) for invoice in invoices]


@router.post('/checkout', response_model=ReceiptOut, status_code=status.HTTP_201_CREATED)
def checkout(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('cashier', 'admin')),
):
    visit = db.get(Visit, payload.visit_id)
    if not visit:
        raise HTTPException(status_code=404, detail='Visit not found')
    if visit.status == VisitStatus.paid:
        raise HTTPException(status_code=400, detail='Visit already paid')
    if db.scalar(select(Invoice).where(Invoice.visit_id == payload.visit_id)):
        raise HTTPException(status_code=400, detail='Receipt already exists for visit')

    prescription = db.scalar(select(Prescription).where(Prescription.visit_id == payload.visit_id))
    if not prescription:
        raise HTTPException(status_code=400, detail='Cannot checkout without prescription')

    items = db.scalars(select(PrescriptionItem).where(PrescriptionItem.prescription_id == prescription.id)).all()
    if not items:
        raise HTTPException(status_code=400, detail='Cannot checkout empty prescription')

    total = db.scalar(
        select(func.coalesce(func.sum(PrescriptionItem.quantity * PrescriptionItem.unit_price), 0)).where(
            PrescriptionItem.prescription_id == prescription.id
        )
    )
    total_amount = Decimal(total)

    invoice = Invoice(visit_id=visit.id, total_amount=total_amount)
    db.add(invoice)
    db.flush()

    for item in items:
        db.add(
            InvoiceItem(
                invoice_id=invoice.id,
                description=f'{item.medication_name} x {item.quantity}',
                amount=Decimal(item.quantity) * Decimal(item.unit_price),
            )
        )

    payment = Payment(invoice_id=invoice.id, method=payload.payment_method, amount=total_amount)
    db.add(payment)

    visit.status = VisitStatus.paid
    db.commit()
    db.refresh(invoice)

    return _to_receipt(db, invoice)


@router.get('/receipts/{invoice_id}', response_model=ReceiptOut)
def get_receipt(
    invoice_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('cashier', 'doctor', 'admin')),
):
    invoice = db.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail='Receipt not found')
    return _to_receipt(db, invoice)


@router.put('/receipts/{invoice_id}', response_model=ReceiptOut)
def update_receipt(
    invoice_id: int,
    payload: ReceiptUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('cashier', 'admin')),
):
    invoice = db.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail='Receipt not found')

    payment = db.scalar(select(Payment).where(Payment.invoice_id == invoice_id).order_by(Payment.id.desc()))
    if payment:
        payment.method = payload.payment_method
    else:
        db.add(Payment(invoice_id=invoice_id, method=payload.payment_method, amount=invoice.total_amount))
    db.commit()
    db.refresh(invoice)
    return _to_receipt(db, invoice)


@router.delete('/receipts/{invoice_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_receipt(
    invoice_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('cashier', 'admin')),
):
    invoice = db.get(Invoice, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail='Receipt not found')

    visit = db.get(Visit, invoice.visit_id)
    db.execute(delete(Payment).where(Payment.invoice_id == invoice_id))
    db.execute(delete(InvoiceItem).where(InvoiceItem.invoice_id == invoice_id))
    db.delete(invoice)
    if visit and visit.status == VisitStatus.paid:
        visit.status = VisitStatus.prescribed
    db.commit()
