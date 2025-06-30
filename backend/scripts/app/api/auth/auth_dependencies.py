"""
This module defines FastAPI dependencies for
- Authenticating requests via HTTP Bearer tokens (AuthN)
- Authorizing based on user roles (AuthZ)

Usage:
    from app.auth_dependencies import get_current_user, require_roles

    @app.get("/data")
    def read_data(current_user=Depends(get_current_user)):
        # any authenticated user
        return {...}

    @app.delete("/users/{id}")
    def delete_user(
        id: int,
        current_user=Depends(require_roles(["admin"]))
    ):
        # only admins
        return {...}
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import List
import os

from app.db.database import get_db
from app.db.models import users
from app.db.schemas.users import UserRead  # Pydantic schema for reading user

# ----- Configuration -----
JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Use HTTPBearer to trigger Swagger UI's bearer input
bearer_scheme = HTTPBearer()

# ----- Helper to decode and verify JWT -----
def decode_jwt(token: str) -> dict:
    """
    Decode a JWT token and return the payload.
    Raises HTTPException 401 if invalid or expired.
    """
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload

# ----- AuthN: Get current user -----
async def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
) -> UserRead:
    """
    1) Extract Bearer token via HTTPBearer
    2) Decode & verify the JWT
    3) Load the user from the DB by sub claim
    4) Return a Pydantic UserRead model
    """
    token = creds.credentials
    payload = decode_jwt(token)
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject",
            headers={"WWW-Authenticate": "Bearer"},
        )

    stmt = select(users).where(users.c.id == int(user_id))
    row = db.execute(stmt).mappings().first()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return UserRead(**row)

# ----- AuthZ: Require specific roles -----
def require_roles(allowed_roles: List[str]):
    """
    Dependency factory that ensures the current user has one of the allowed roles.
    Usage in route:
        current_user=Depends(require_roles(["contributeur","admin"]))
    """
    async def role_checker(current_user: UserRead = Depends(get_current_user)) -> UserRead:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient privileges"
            )
        return current_user
    return role_checker
