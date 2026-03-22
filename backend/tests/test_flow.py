from conftest import login


def _auth_header(token: str) -> dict:
    return {'Authorization': f'Bearer {token}'}


def test_rbac_block_doctor_checkout(client):
    doctor_token = login(client, 'doctor1', 'doctor123')
    resp = client.post('/api/v1/billing/checkout', json={'visit_id': 1, 'payment_method': 'cash'}, headers=_auth_header(doctor_token))
    assert resp.status_code in {403, 404, 400}


def test_full_outpatient_closed_loop(client):
    doctor_token = login(client, 'doctor1', 'doctor123')
    cashier_token = login(client, 'cashier1', 'cashier123')

    patient = client.post(
        '/api/v1/patients',
        json={
            'mrn': 'MRN-0001',
            'full_name': '张三',
            'gender': 'M',
            'birth_date': '1990-01-01',
            'phone': '13800000000',
        },
        headers=_auth_header(doctor_token),
    )
    assert patient.status_code == 201
    patient_id = patient.json()['id']

    visit = client.post(
        '/api/v1/visits',
        json={
            'patient_id': patient_id,
            'department': '内科',
            'doctor_name': '李医生',
            'chief_complaint': '发热',
        },
        headers=_auth_header(doctor_token),
    )
    assert visit.status_code == 201
    visit_id = visit.json()['id']

    diagnosis = client.post(
        f'/api/v1/visits/{visit_id}/diagnosis',
        json={'diagnosis_text': '上呼吸道感染', 'notes': '多喝水'},
        headers=_auth_header(doctor_token),
    )
    assert diagnosis.status_code == 200

    prescription = client.post(
        '/api/v1/prescriptions',
        json={
            'visit_id': visit_id,
            'items': [
                {'medication_name': '对乙酰氨基酚', 'quantity': 2, 'unit_price': 12.5},
                {'medication_name': '维生素C', 'quantity': 1, 'unit_price': 8.0},
            ],
        },
        headers=_auth_header(doctor_token),
    )
    assert prescription.status_code == 201

    checkout = client.post(
        '/api/v1/billing/checkout',
        json={'visit_id': visit_id, 'payment_method': 'cash'},
        headers=_auth_header(cashier_token),
    )
    assert checkout.status_code == 201
    receipt = checkout.json()
    assert float(receipt['total_amount']) == 33.0

    receipt_get = client.get(
        f"/api/v1/billing/receipts/{receipt['invoice_id']}",
        headers=_auth_header(cashier_token),
    )
    assert receipt_get.status_code == 200

    duplicate_pay = client.post(
        '/api/v1/billing/checkout',
        json={'visit_id': visit_id, 'payment_method': 'cash'},
        headers=_auth_header(cashier_token),
    )
    assert duplicate_pay.status_code == 400
