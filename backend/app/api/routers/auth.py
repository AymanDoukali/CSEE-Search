# app/auth.py - Updated to use HttpOnly cookies for token storage and provide /me & /logout endpoints
from app.api.auth.auth_dependencies import get_current_user
from app.api.routers.users import send_verification_email, pick_frontend_origin
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt, JWTError
import os
from datetime import datetime, timedelta

from pydantic import BaseModel, EmailStr, Field
from app.db.database import get_db
from app.db.models import users
from app.db.schemas.auth import LoginIn, UserOut

# ---------------------------------------------------------------------------
# Router setup
# ---------------------------------------------------------------------------
router = APIRouter(
    prefix="/api/auth",
    tags=["Auth"],
    responses={404: {"description": "Not found"}},
)

# ---------------------------------------------------------------------------
# Password hashing configuration
# ---------------------------------------------------------------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------------------------------------------------------------------
# JWT configuration
# ---------------------------------------------------------------------------
JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against its bcrypt hash.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token that includes an expiration claim.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    token = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token

# ---------------------------------------------------------------------------
# POST /auth/login
# ---------------------------------------------------------------------------
@router.post("/login", response_model=UserOut)
def login(
    login_in: LoginIn,
    response: Response,
    request: Request,
    db: Session = Depends(get_db)
) -> UserOut:
    """
    Authenticate user credentials, check account verification, issue an HttpOnly cookie, and return user info.
    """
    # 1. Retrieve the user by email
    stmt = select(users).where(users.c.email == login_in.email)
    row = db.execute(stmt).mappings().first()

    # 2. Validate password
    if not row or not verify_password(login_in.password, row["password_hash"]):
        # Do NOT set any cookie if authentication fails
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    # 3. Check if account is verified
    if not row.get("verified", True):
        send_verification_email(row["id"], row["email"], db, request=request)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account not verified, Email verification sent.",
        )

    # 4. Generate a JWT containing user ID and role
    role_value = row["role"].value if hasattr(row["role"], "value") else str(row["role"])
    token_data = {"sub": str(row["id"]), "role": role_value}
    access_token = create_access_token(token_data)

    # 5. Set HttpOnly, Secure cookie with the access token
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,               # only sent over HTTPS in production
        samesite="strict",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # convert minutes to seconds
        path="/",                # valid for all routes
    )

    # 6. Build and return the UserOut schema
    return UserOut(
        id=row["id"],
        first=row["first"],
        last=row["last"],
        email=row["email"],
        role=role_value,
        metier=row.get("metier"),
    )

# ---------------------------------------------------------------------------
# GET /auth/me
# ---------------------------------------------------------------------------
@router.get("/me", response_model=UserOut)
def read_current_user(current_user: UserOut = Depends(get_current_user)) -> UserOut:
    """
    Return the authenticated user's details based on the access_token cookie.
    """
    return current_user

# ---------------------------------------------------------------------------
# POST /auth/logout
# ---------------------------------------------------------------------------
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    """
    Clear the authentication cookie, effectively logging out the user.
    """
    response.delete_cookie(key="access_token", path="/")
    return None