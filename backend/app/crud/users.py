# app/crud/user.py
from sqlalchemy import select, delete, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from passlib.context import CryptContext

from app.db.models import users
from app.db.schemas.users import UserCreate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def create_user(db: Session, data: UserCreate) -> dict:
    stmt = select(users).where(users.c.email == data.email)
    if db.execute(stmt).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")

    new_data = {
        "first": data.first,
        "last": data.last,
        "email": data.email,
        "password_hash": hash_password(data.password),
    }
    try:
        result = db.execute(
            users.insert().values(**new_data).returning(*users.c)
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Could not create user")
    return result.mappings().first()

def delete_user(db: Session, user_id: int) -> None:
    stmt = select(users).where(users.c.id == user_id)
    if not db.execute(stmt).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    db.execute(delete(users).where(users.c.id == user_id))
    db.commit()

def list_users(db: Session) -> list[dict]:
    return db.execute(select(users)).mappings().all()

def update_user_metier(db: Session, user_id: int, metier_id: int) -> dict:
    stmt = select(users).where(users.c.id == user_id)
    if not db.execute(stmt).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    db.execute(
        update(users)
        .where(users.c.id == user_id)
        .values(metier=metier_id)
    )
    db.commit()
    return db.execute(stmt).mappings().first()

def update_user_role(db: Session, user_id: int, role: str) -> dict:
    stmt = select(users).where(users.c.id == user_id)
    if not db.execute(stmt).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    db.execute(
        update(users)
        .where(users.c.id == user_id)
        .values(role=role)
    )
    db.commit()
    return db.execute(stmt).mappings().first()

def reset_password(db: Session, user_id: int, new_password: str) -> None:
    stmt = select(users).where(users.c.id == user_id)
    row = db.execute(stmt).first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    db.execute(
        update(users)
        .where(users.c.id == user_id)
        .values(password_hash=hash_password(new_password))
    )
    db.commit()


def get_user_by_email(db, email: str):
    return db.execute(select(users).where(users.c.email == email)).mappings().first()

def get_user_by_id(db, user_id: int):
    return db.execute(select(users).where(users.c.id == user_id)).mappings().first()

def verify_user_email(db, user_id: int):
    db.execute(
        update(users).where(users.c.id == user_id).values(verified=True)
    )
    db.commit()

def update_user_password(db: Session, user_id: int, new_password: str):
    hashed = hash_password(new_password)
    db.execute(
        update(users).where(users.c.id == user_id).values(password_hash=hashed)
    )
    db.commit()
