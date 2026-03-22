import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.db import Base, get_db
from app.main import app
from app.models import Role, User
from app.security import get_password_hash

TEST_DB = './test_litehis.db'
TEST_DB_URL = f'sqlite+pysqlite:///{TEST_DB}'


def _seed_basics(db: Session):
    roles = {}
    for name in ['admin', 'doctor', 'cashier']:
        role = Role(name=name, description=name)
        db.add(role)
        db.flush()
        roles[name] = role

    users = [
        ('admin', 'Admin', 'admin123', ['admin']),
        ('doctor1', 'Doctor', 'doctor123', ['doctor']),
        ('cashier1', 'Cashier', 'cashier123', ['cashier']),
    ]

    for username, full_name, password, role_names in users:
        user = User(username=username, full_name=full_name, hashed_password=get_password_hash(password))
        user.roles = [roles[r] for r in role_names]
        db.add(user)

    db.commit()


@pytest.fixture(scope='session')
def client() -> Generator[TestClient, None, None]:
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    engine = create_engine(TEST_DB_URL, connect_args={'check_same_thread': False})
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        if not db.scalar(select(User).where(User.username == 'admin')):
            _seed_basics(db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


def login(client: TestClient, username: str, password: str) -> str:
    resp = client.post('/api/v1/auth/login', json={'username': username, 'password': password})
    assert resp.status_code == 200
    return resp.json()['access_token']
