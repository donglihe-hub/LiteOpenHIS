from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Role, User
from app.security import get_password_hash


DEFAULT_USERS = [
    {'username': 'admin', 'full_name': '系统管理员', 'password': 'admin123', 'roles': ['admin']},
    {'username': 'doctor1', 'full_name': '门诊医生', 'password': 'doctor123', 'roles': ['doctor']},
    {'username': 'cashier1', 'full_name': '收费员', 'password': 'cashier123', 'roles': ['cashier']},
]


def seed_defaults(db: Session) -> None:
    role_map = {}
    for role_name, desc in [
        ('admin', '系统管理员'),
        ('doctor', '医生'),
        ('cashier', '收费员'),
    ]:
        role = db.scalar(select(Role).where(Role.name == role_name))
        if not role:
            role = Role(name=role_name, description=desc)
            db.add(role)
            db.flush()
        role_map[role_name] = role

    for item in DEFAULT_USERS:
        user = db.scalar(select(User).where(User.username == item['username']))
        if user:
            continue
        user = User(
            username=item['username'],
            full_name=item['full_name'],
            hashed_password=get_password_hash(item['password']),
            is_active=True,
        )
        user.roles = [role_map[name] for name in item['roles']]
        db.add(user)

    db.commit()
