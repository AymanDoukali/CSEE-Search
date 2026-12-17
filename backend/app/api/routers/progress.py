# app/api/v1/routers/progress.py

from fastapi import APIRouter, Depends, status
from typing import List

from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.db.schemas.progress import (
    UserProgressRead,
    UserProgressUpdate,
    UserProgressWithModuleName
)
from app.crud.progress import (
    list_all_user_progress,
    list_user_progress,
    get_user_module_progress,
    update_user_progress
)


router = APIRouter(
    prefix="/api/users",
    tags=["Progress"],
    dependencies=[Depends(get_current_user)]
)

# 1. List my progress
@router.get(
    "/me/progress",
    response_model=List[UserProgressRead]
)
def api_list_my_progress(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rows = list_user_progress(db, current_user.id)
    return [UserProgressRead(**r) for r in rows]

# 2. Get my progress on one module
@router.get(
    "/me/progress/{module_id}",
    response_model=UserProgressRead
)
def api_get_my_progress(
    module_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    row = get_user_module_progress(db, current_user.id, module_id)
    return UserProgressRead(**row)

# 3. List any user’s progress (admin)
@router.get(
    "/{user_id}/progress",
    response_model=List[UserProgressRead],
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_list_user_progress(
    user_id: int,
    db: Session = Depends(get_db)
):
    rows = list_user_progress(db, user_id)
    return [UserProgressRead(**r) for r in rows]

# 4. Get one user’s progress (admin)
@router.get(
    "/{user_id}/progress/{module_id}",
    response_model=UserProgressRead,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_get_user_progress(
    user_id: int,
    module_id: int,
    db: Session = Depends(get_db)
):
    row = get_user_module_progress(db, user_id, module_id)
    return UserProgressRead(**row)

# 5. Update a user’s progress (admin)
@router.patch(
    "/{user_id}/progress/{module_id}",
    response_model=UserProgressRead,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_update_user_progress(
    user_id: int,
    module_id: int,
    data: UserProgressUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Admin: update status; sets timestamps & validator automatically.
    """
    row = update_user_progress(
        db, user_id, module_id, data, current_user.id
    )
    return UserProgressRead(**row)

from app.crud.progress import create_user_progress

# ...existing code...

@router.post(
    "/me/progress/{module_id}",
    response_model=UserProgressRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create my progress for a module"
)
def api_create_my_progress(
    module_id: int,
    data: UserProgressUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new progress record for the current user and module.
    """
    row = create_user_progress(db, current_user.id, module_id, data)
    return UserProgressRead(**row)

@router.get(
    "/progress",
    response_model=List[UserProgressWithModuleName],
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_list_all_progress(
    db: Session = Depends(get_db)
):
    """
    Admin: Get progress records for all users across all modules.
    """
    rows = list_all_user_progress(db)
    return [UserProgressWithModuleName(**r) for r in rows]