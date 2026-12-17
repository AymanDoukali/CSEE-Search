# app/api/v1/routers/user.py
import os
from urllib.parse import urlparse
from fastapi import APIRouter, Depends, status, Response, Request
from typing import List, Optional
from datetime import datetime, timedelta
from jose import jwt, JWTError

from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.db.schemas.users import (
    PasswordResetOut, PasswordResetRequestOut, UserCreate, UserRead, MetierIn, RoleIn, PasswordResetIn
)
from app.crud.users import (
    create_user, delete_user, list_users,
    update_user_metier, update_user_password, update_user_role, reset_password
)
from utils.emails import send_email, send_email_via_brevo
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from app.db.models import users
from app.db.schemas.users import PasswordResetRequestIn
from app.crud.users import get_user_by_email
from fastapi import HTTPException
from sqlalchemy import update
from pydantic import BaseModel
from app.crud.users import verify_user_email
from app.db.schemas.users import EmailVerifyIn, EmailVerifyOut

# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------
SECRET_KEY = os.getenv("JWT_SECRET", "change-me")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

def create_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=30))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(token: str, expected_purpose: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("purpose") != expected_purpose:
            raise ValueError("Invalid purpose")
        return payload
    except (JWTError, ValueError):
        raise ValueError("Invalid or expired token")
    
# UNDER TESTING
ALLOWED_ORIGINS = {o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()}
DEFAULT_FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")  # fallback

def pick_frontend_origin(request: Request) -> str:
    # Priority: custom header → Origin → Referer → env fallback
    raw = (
        request.headers.get("x-frontend-origin")
        or request.headers.get("origin")
        or request.headers.get("referer")
        or DEFAULT_FRONTEND_URL
    )
    parsed = urlparse(raw)
    origin = f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme and parsed.netloc else DEFAULT_FRONTEND_URL

    return origin

def send_verification_email(user_id:int, email: EmailStr, db, request: Request = None):
    token = create_token({"sub": str(user_id), "purpose": "verify_email"})

    #verification_url = f"{os.getenv('FRONTEND_URL')}/verify-email?token={token}"

    #--- 
    # UNDER TESTING
    verification_url = f"{pick_frontend_origin(request)}/verify-email?token={token}" if request else f"{os.getenv('FRONTEND_URL')}/verify-email?token={token}"
    #---
    user = get_user_by_email(db, email)
    #send_email(
    #    to_email=email,
    #    subject="Vérification de votre adresse e-mail",
    #    body=f"Veuillez cliquer sur le lien suivant pour vérifier votre adresse e-mail :\n{verification_url}"
    #)
    email_path = os.path.join(os.path.dirname(__file__), "../../../utils/emails/email.html")
    with open(email_path, "r", encoding="utf-8") as f:
        html_body = f.read()

    # Replace placeholders in the HTML template
    html_body = html_body.replace("{{ user_name }}", user['first'])
    html_body = html_body.replace("{{ url }}", verification_url)
    html_body = html_body.replace("{{ year }}", str(datetime.now().year))
    html_body = html_body.replace("{{ platform_name }}", os.getenv("APP_NAME", "KIP - CSEE"))
    
    send_email_via_brevo(
        to_email=email,
        subject="Vérification de votre adresse e-mail",
        body=html_body
    )

def send_password_reset_email(user_id: int, email: EmailStr, db, request: Request):
    token = create_token({"sub": str(user_id), "purpose": "reset_password"})
    reset_url = f"{pick_frontend_origin(request)}/reset-password?token={token}"


    user = get_user_by_email(db, email)

    email_path = os.path.join(os.path.dirname(__file__), "../../../utils/emails/password.html")
    with open(email_path, "r", encoding="utf-8") as f:
        html_body = f.read()

    # Replace placeholders in the HTML template
    html_body = html_body.replace("{{ user_name }}", user['first'])
    html_body = html_body.replace("{{ reset_url }}", reset_url)
    html_body = html_body.replace("{{ year }}", str(datetime.now().year))
    html_body = html_body.replace("{{ platform_name }}", os.getenv("APP_NAME", "KIP - CSEE"))

    send_email_via_brevo(
        to_email=email,
        subject="Réinitialisation de votre mot de passe",
        body=html_body
    )
# ------------------------------------------------------------------------------

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def api_create_user(
    user_in: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    # Create user
    row = create_user(db, user_in)

    # Email verification

    send_verification_email(row['id'], user_in.email, db, request=request)
    
    return UserRead(**row)

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    delete_user(db, user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get(
    "",
    response_model=List[UserRead],
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_list_users(db: Session = Depends(get_db)):
    rows = list_users(db)
    return [UserRead(**r) for r in rows]

@router.patch(
    "/{user_id}/metier",
    response_model=UserRead,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_update_metier(
    user_id: int,
    data: MetierIn,
    db: Session = Depends(get_db)
):
    row = update_user_metier(db, user_id, data.metier)
    return UserRead(**row)

@router.patch(
    "/{user_id}/role",
    response_model=UserRead,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_update_role(
    user_id: int,
    data: RoleIn,
    db: Session = Depends(get_db)
):
    row = update_user_role(db, user_id, data.role)
    return UserRead(**row)

@router.post("/request-password-reset", response_model=PasswordResetRequestOut, status_code=status.HTTP_202_ACCEPTED)
def api_request_password_reset(
    data: PasswordResetRequestIn,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_user_by_email(db, data.email)
    # Always return the same response to avoid leaking user existence
    if user:
        token = create_token({"sub": str(user["id"]), "purpose": "reset_password"})
        reset_url = f"{pick_frontend_origin(request)}/reset-password?token={token}"
        send_password_reset_email(
            user_id=user["id"],
            email=data.email,
            db=db,
            request=request
        )
    # Do not reveal if the email exists
    return PasswordResetRequestOut(
        success=True,
        detail="If the email exists, a password reset link has been sent."
    )

@router.post("/reset-password", response_model=PasswordResetOut)
def api_reset_password(
    data: PasswordResetIn,
    db: Session = Depends(get_db)
):
    try:
        payload = verify_token(data.token, expected_purpose="reset_password")
        user_id = int(payload["sub"])
    except ValueError:
        raise HTTPException(400, "Invalid or expired token")

    update_user_password(db, user_id, data.new_password)
    return PasswordResetOut(success=True, detail="Password successfully updated")


@router.post("/verify-email", response_model=EmailVerifyOut)
def api_verify_email(data: EmailVerifyIn, db: Session = Depends(get_db)):
    try:
        payload = verify_token(data.token, expected_purpose="verify_email")
        user_id = int(payload["sub"])
    except ValueError:
        return EmailVerifyOut(success=False, detail="Invalid or expired token")

    success = verify_user_email(db, user_id)
    if success:
        return EmailVerifyOut(success=True, detail="Email verified successfully")
    else:
        return EmailVerifyOut(success=False, detail="User not found or already verified")
