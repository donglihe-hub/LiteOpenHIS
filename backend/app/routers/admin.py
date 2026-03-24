from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.db import get_db
from app.deps import get_current_user, require_roles
from app.models import Role, User
from app.schemas import RoleCreate, RoleOut, RoleUpdate, UserCreate, UserOut, UserUpdate
from app.security import get_password_hash

router = APIRouter(prefix='/admin', tags=['admin'])


@router.get('/roles', response_model=list[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    return db.scalars(select(Role).order_by(Role.name.asc())).all()


@router.get('/roles/{role_id}', response_model=RoleOut)
def get_role(
    role_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail='Role not found')
    return role


@router.post('/roles', response_model=RoleOut, status_code=status.HTTP_201_CREATED)
def create_role(
    payload: RoleCreate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    if db.scalar(select(Role).where(Role.name == payload.name)):
        raise HTTPException(status_code=400, detail='Role already exists')
    role = Role(name=payload.name, description=payload.description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


@router.put('/roles/{role_id}', response_model=RoleOut)
def update_role(
    role_id: int,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail='Role not found')
    exists = db.scalar(select(Role).where(Role.name == payload.name, Role.id != role_id))
    if exists:
        raise HTTPException(status_code=400, detail='Role name already exists')
    role.name = payload.name
    role.description = payload.description
    db.commit()
    db.refresh(role)
    return role


@router.delete('/roles/{role_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    role = db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail='Role not found')
    db.delete(role)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail='Role is assigned to users and cannot be deleted') from exc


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


@router.get('/users/{user_id}', response_model=UserOut)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    user = db.scalar(select(User).options(selectinload(User.roles)).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    return UserOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        roles=[role.name for role in user.roles],
    )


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


@router.put('/users/{user_id}', response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(require_roles('admin')),
):
    user = db.scalar(select(User).options(selectinload(User.roles)).where(User.id == user_id))
    if not user:
        raise HTTPException(status_code=404, detail='User not found')

    roles = db.scalars(select(Role).where(Role.name.in_(payload.roles))).all() if payload.roles else []
    if payload.roles and len({r.name for r in roles}) != len(set(payload.roles)):
        raise HTTPException(status_code=400, detail='One or more roles do not exist')

    user.full_name = payload.full_name
    if payload.password:
        user.hashed_password = get_password_hash(payload.password)
    user.roles = roles
    db.commit()
    db.refresh(user)
    return UserOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        roles=[role.name for role in user.roles],
    )


@router.delete('/users/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: object = Depends(require_roles('admin')),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    if user.username == current_user.username:
        raise HTTPException(status_code=400, detail='Cannot delete current login user')

    db.delete(user)
    db.commit()
