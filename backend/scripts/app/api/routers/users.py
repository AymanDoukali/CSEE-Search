# app/api/v1/routers/user.py
from fastapi import APIRouter, Depends, status, Response
from typing import List

from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.db.schemas.users import (
    UserCreate, UserRead, MetierIn, RoleIn, PasswordResetIn
)
from app.crud.users import (
    create_user, delete_user, list_users,
    update_user_metier, update_user_role, reset_password
)

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def api_create_user(
    user_in: UserCreate,
    db: Session = Depends(get_db),
):
    row = create_user(db, user_in)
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
    "/",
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

@router.post(
    "/{user_id}/reset-password",
    status_code=status.HTTP_204_NO_CONTENT
)
def api_reset_password(
    user_id: int,
    data: PasswordResetIn,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # enforce old_password check for non-admins here if needed
    reset_password(db, user_id, data.new_password)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
