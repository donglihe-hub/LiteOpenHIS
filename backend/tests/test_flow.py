from conftest import login


def _auth_header(token: str) -> dict:
    return {'Authorization': f'Bearer {token}'}


def test_rbac_block_doctor_checkout(client):
    doctor_token = login(client, 'doctor1', 'doctor123')
    resp = client.post('/api/v1/billing/checkout', json={'visit_id': 1, 'payment_method': 'cash'}, headers=_auth_header(doctor_token))
    assert resp.status_code in {403, 404, 400}


def test_patient_crud(client):
    doctor_token = login(client, 'doctor1', 'doctor123')

    create_resp = client.post(
        '/api/v1/patients',
        json={
            'mrn': 'MRN-CRUD-1',
            'full_name': '李四',
            'gender': 'M',
            'birth_date': '1988-08-08',
            'phone': '13900000000',
        },
        headers=_auth_header(doctor_token),
    )
    assert create_resp.status_code == 201
    patient_id = create_resp.json()['id']

    get_resp = client.get(f'/api/v1/patients/{patient_id}', headers=_auth_header(doctor_token))
    assert get_resp.status_code == 200
    assert get_resp.json()['mrn'] == 'MRN-CRUD-1'

    update_resp = client.put(
        f'/api/v1/patients/{patient_id}',
        json={
            'mrn': 'MRN-CRUD-1',
            'full_name': '李四(更新)',
            'gender': 'F',
            'birth_date': '1988-08-08',
            'phone': '13911112222',
        },
        headers=_auth_header(doctor_token),
    )
    assert update_resp.status_code == 200
    assert update_resp.json()['full_name'] == '李四(更新)'

    delete_resp = client.delete(f'/api/v1/patients/{patient_id}', headers=_auth_header(doctor_token))
    assert delete_resp.status_code == 204

    get_deleted_resp = client.get(f'/api/v1/patients/{patient_id}', headers=_auth_header(doctor_token))
    assert get_deleted_resp.status_code == 404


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


def test_extended_crud_for_core_modules(client):
    admin_token = login(client, 'admin', 'admin123')
    doctor_token = login(client, 'doctor1', 'doctor123')
    cashier_token = login(client, 'cashier1', 'cashier123')

    # visits + diagnosis CRUD
    patient = client.post(
        '/api/v1/patients',
        json={
            'mrn': 'MRN-CRUD-ALL-1',
            'full_name': '王五',
            'gender': 'M',
            'birth_date': '1991-01-01',
            'phone': '13600000000',
        },
        headers=_auth_header(doctor_token),
    )
    patient_id = patient.json()['id']
    visit = client.post(
        '/api/v1/visits',
        json={'patient_id': patient_id, 'department': '外科', 'doctor_name': '赵医生', 'chief_complaint': '疼痛'},
        headers=_auth_header(doctor_token),
    )
    assert visit.status_code == 201
    visit_id = visit.json()['id']

    visit_get = client.get(f'/api/v1/visits/{visit_id}', headers=_auth_header(doctor_token))
    assert visit_get.status_code == 200

    visit_put = client.put(
        f'/api/v1/visits/{visit_id}',
        json={
            'patient_id': patient_id,
            'department': '骨科',
            'doctor_name': '赵医生',
            'chief_complaint': '关节疼',
            'status': 'in_consultation',
        },
        headers=_auth_header(doctor_token),
    )
    assert visit_put.status_code == 200
    assert visit_put.json()['department'] == '骨科'

    diag = client.post(
        f'/api/v1/visits/{visit_id}/diagnosis',
        json={'diagnosis_text': '扭伤', 'notes': '观察'},
        headers=_auth_header(doctor_token),
    )
    assert diag.status_code == 200
    diag_get = client.get(f'/api/v1/visits/{visit_id}/diagnosis', headers=_auth_header(doctor_token))
    assert diag_get.status_code == 200
    diag_put = client.put(
        f'/api/v1/visits/{visit_id}/diagnosis',
        json={'diagnosis_text': '轻度扭伤', 'notes': '休息'},
        headers=_auth_header(doctor_token),
    )
    assert diag_put.status_code == 200

    # prescription CRUD
    p = client.post(
        '/api/v1/prescriptions',
        json={'visit_id': visit_id, 'items': [{'medication_name': '止痛药', 'quantity': 1, 'unit_price': 10}]},
        headers=_auth_header(doctor_token),
    )
    assert p.status_code == 201
    pid = p.json()['id']
    p_get = client.get(f'/api/v1/prescriptions/{pid}', headers=_auth_header(doctor_token))
    assert p_get.status_code == 200
    p_put = client.put(
        f'/api/v1/prescriptions/{pid}',
        json={'visit_id': visit_id, 'items': [{'medication_name': '消炎药', 'quantity': 2, 'unit_price': 5}]},
        headers=_auth_header(doctor_token),
    )
    assert p_put.status_code == 200

    # billing(receipt) CRUD
    checkout = client.post(
        '/api/v1/billing/checkout',
        json={'visit_id': visit_id, 'payment_method': 'cash'},
        headers=_auth_header(cashier_token),
    )
    assert checkout.status_code == 201
    invoice_id = checkout.json()['invoice_id']
    r_list = client.get('/api/v1/billing/receipts', headers=_auth_header(cashier_token))
    assert r_list.status_code == 200
    r_put = client.put(
        f'/api/v1/billing/receipts/{invoice_id}',
        json={'payment_method': 'wechat'},
        headers=_auth_header(cashier_token),
    )
    assert r_put.status_code == 200

    # admin roles/users CRUD
    role_create = client.post(
        '/api/v1/admin/roles',
        json={'name': 'auditor', 'description': '审计员'},
        headers=_auth_header(admin_token),
    )
    assert role_create.status_code == 201
    role_id = role_create.json()['id']
    role_put = client.put(
        f'/api/v1/admin/roles/{role_id}',
        json={'name': 'auditor2', 'description': '审计员2'},
        headers=_auth_header(admin_token),
    )
    assert role_put.status_code == 200

    user_create = client.post(
        '/api/v1/admin/users',
        json={'username': 'user_for_crud', 'full_name': '测试用户', 'password': '123456', 'roles': ['auditor2']},
        headers=_auth_header(admin_token),
    )
    assert user_create.status_code == 201
    user_id = user_create.json()['id']
    user_put = client.put(
        f'/api/v1/admin/users/{user_id}',
        json={'full_name': '测试用户更新', 'password': '654321', 'roles': ['auditor2']},
        headers=_auth_header(admin_token),
    )
    assert user_put.status_code == 200
    user_del = client.delete(f'/api/v1/admin/users/{user_id}', headers=_auth_header(admin_token))
    assert user_del.status_code == 204
    role_del = client.delete(f'/api/v1/admin/roles/{role_id}', headers=_auth_header(admin_token))
    assert role_del.status_code == 204

    # cleanup on workflow entities
    rec_del = client.delete(f'/api/v1/billing/receipts/{invoice_id}', headers=_auth_header(cashier_token))
    assert rec_del.status_code == 204
    p_del = client.delete(f'/api/v1/prescriptions/{pid}', headers=_auth_header(doctor_token))
    assert p_del.status_code == 204
    d_del = client.delete(f'/api/v1/visits/{visit_id}/diagnosis', headers=_auth_header(doctor_token))
    assert d_del.status_code == 204
    v_del = client.delete(f'/api/v1/visits/{visit_id}', headers=_auth_header(doctor_token))
    assert v_del.status_code == 204
