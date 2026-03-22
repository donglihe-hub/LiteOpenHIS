"""initial schema

Revision ID: 0001_init
Revises:
Create Date: 2026-03-22
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    visit_status = postgresql.ENUM(
        'registered',
        'in_consultation',
        'prescribed',
        'paid',
        'completed',
        name='visitstatus',
        create_type=False,
    )
    visit_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        'roles',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=32), nullable=False, unique=True),
        sa.Column('description', sa.String(length=120), nullable=False),
    )

    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(length=50), nullable=False, unique=True),
        sa.Column('full_name', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_users_username', 'users', ['username'])

    op.create_table(
        'user_roles',
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('role_id', sa.Integer(), sa.ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    )

    op.create_table(
        'patients',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('mrn', sa.String(length=30), nullable=False, unique=True),
        sa.Column('full_name', sa.String(length=100), nullable=False),
        sa.Column('gender', sa.String(length=10), nullable=False),
        sa.Column('birth_date', sa.Date(), nullable=False),
        sa.Column('phone', sa.String(length=30), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_patients_mrn', 'patients', ['mrn'])

    op.create_table(
        'visits',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('patient_id', sa.Integer(), sa.ForeignKey('patients.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('department', sa.String(length=80), nullable=False),
        sa.Column('doctor_name', sa.String(length=80), nullable=False),
        sa.Column('chief_complaint', sa.Text(), nullable=False),
        sa.Column('status', visit_status, nullable=False),
        sa.Column('registered_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_visits_patient_id', 'visits', ['patient_id'])

    op.create_table(
        'diagnoses',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('visit_id', sa.Integer(), sa.ForeignKey('visits.id', ondelete='CASCADE'), nullable=False),
        sa.Column('diagnosis_text', sa.Text(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint('visit_id', name='uq_diagnosis_visit'),
    )
    op.create_index('ix_diagnoses_visit_id', 'diagnoses', ['visit_id'])

    op.create_table(
        'prescriptions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('visit_id', sa.Integer(), sa.ForeignKey('visits.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_prescriptions_visit_id', 'prescriptions', ['visit_id'])

    op.create_table(
        'prescription_items',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('prescription_id', sa.Integer(), sa.ForeignKey('prescriptions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('medication_name', sa.String(length=120), nullable=False),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('unit_price', sa.Numeric(10, 2), nullable=False),
    )
    op.create_index('ix_prescription_items_prescription_id', 'prescription_items', ['prescription_id'])

    op.create_table(
        'invoices',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('visit_id', sa.Integer(), sa.ForeignKey('visits.id', ondelete='RESTRICT'), nullable=False, unique=True),
        sa.Column('total_amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('paid_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_invoices_visit_id', 'invoices', ['visit_id'])

    op.create_table(
        'invoice_items',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('invoice_id', sa.Integer(), sa.ForeignKey('invoices.id', ondelete='CASCADE'), nullable=False),
        sa.Column('description', sa.String(length=200), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
    )
    op.create_index('ix_invoice_items_invoice_id', 'invoice_items', ['invoice_id'])

    op.create_table(
        'payments',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('invoice_id', sa.Integer(), sa.ForeignKey('invoices.id', ondelete='CASCADE'), nullable=False),
        sa.Column('method', sa.String(length=30), nullable=False),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('paid_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_payments_invoice_id', 'payments', ['invoice_id'])


def downgrade() -> None:
    op.drop_index('ix_payments_invoice_id', table_name='payments')
    op.drop_table('payments')

    op.drop_index('ix_invoice_items_invoice_id', table_name='invoice_items')
    op.drop_table('invoice_items')

    op.drop_index('ix_invoices_visit_id', table_name='invoices')
    op.drop_table('invoices')

    op.drop_index('ix_prescription_items_prescription_id', table_name='prescription_items')
    op.drop_table('prescription_items')

    op.drop_index('ix_prescriptions_visit_id', table_name='prescriptions')
    op.drop_table('prescriptions')

    op.drop_index('ix_diagnoses_visit_id', table_name='diagnoses')
    op.drop_table('diagnoses')

    op.drop_index('ix_visits_patient_id', table_name='visits')
    op.drop_table('visits')

    op.drop_index('ix_patients_mrn', table_name='patients')
    op.drop_table('patients')

    op.drop_table('user_roles')

    op.drop_index('ix_users_username', table_name='users')
    op.drop_table('users')

    op.drop_table('roles')

    postgresql.ENUM(name='visitstatus').drop(op.get_bind(), checkfirst=True)