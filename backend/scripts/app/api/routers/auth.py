from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt
import os
from datetime import datetime, timedelta

from pydantic import BaseModel, EmailStr, Field
from app.db.database import get_db
from app.db.models import users
from app.db.schemas.auth import TokenOut, LoginIn

# Define router
router = APIRouter(prefix="/auth", tags=["Auth"])

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration\JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
JWT_SECRET = os.getenv("JWT_SECRET", "change-me")



# Utilities
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)

# Login endpoint
@router.post("/login", response_model=TokenOut)
def login(login_in: LoginIn, db: Session = Depends(get_db)):
    # 1. Fetch user by email
    stmt = select(users).where(users.c.email == login_in.email)
    user = db.execute(stmt).mappings().first()
    if not user or not verify_password(login_in.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 2. Prepare JWT payload (ensure role is a string)
    role_value = user["role"].value if hasattr(user["role"], "value") else str(user["role"])
    token_data = {"sub": str(user["id"]), "role": role_value}

    # 3. Create and return access token
    access_token = create_access_token(token_data)
    return TokenOut(access_token=access_token)
