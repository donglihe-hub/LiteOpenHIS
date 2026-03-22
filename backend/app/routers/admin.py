from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.deps import require_roles
from app.models import Role, User
from app.schemas import RoleOut, UserCreate, UserOut
from app.security import get_password_hash

router = APIRouter(prefix='/admin', tags=['admin'])


@router.get('/roles', response_model=list[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    return db.scalars(select(Role).order_by(Role.name.asc())).all()


@router.get('/users', response_model=list[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    users = db.scalars(select(User).options(selectinload(User.roles)).order_by(User.id.asc())).all()
    return [
        UserOut(
            id=u.id,
            username=u.username,
            full_name=u.full_name,
            roles=[role.name for role in u.roles],
        )
        for u in users
    ]


@router.post('/users', response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    if db.scalar(select(User).where(User.username == payload.username)):
        raise HTTPException(status_code=400, detail='Username already exists')

    roles = db.scalars(select(Role).where(Role.name.in_(payload.roles))).all() if payload.roles else []
    role_names = {r.name for r in roles}
    if payload.roles and len(role_names) != len(set(payload.roles)):
        raise HTTPException(status_code=400, detail='One or more roles do not exist')

    user = User(
        username=payload.username,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
    )
    user.roles = roles
    db.add(user)
    db.commit()
    db.refresh(user)

    return UserOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        roles=[role.name for role in user.roles],
    )
