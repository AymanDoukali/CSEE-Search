import os
from fastapi import (
    APIRouter, Depends, UploadFile, File,
    HTTPException, status
)
from typing import List
from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.db.schemas.assignment import AssignmentRead
from app.crud.assignment import (
    submit_assignment, list_module_assignments,
    get_user_assignment, delete_assignment
)
from app.crud.module import get_module  # to fetch folder_name

LEARNING_MODULES_ROOT = os.getenv("LEARNING_MODULES_ROOT", "../../../../src/Learning")

router = APIRouter(
    prefix="/modules/{module_id}/assignments",
    tags=["Assignments"],
    dependencies=[Depends(get_current_user)]
)

@router.post(
    "",
    response_model=AssignmentRead,
    status_code=status.HTTP_201_CREATED
)
async def api_submit_assignment(
    module_id: int,
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    User: Upload or re-upload assignment for a module.
    Now saves the file under:
       {LEARNING_MODULES_ROOT}/{module.folder_name}/submissions/{first_last}/{filename}
    instead of using the numeric user ID.
    """

    # 1. Fetch folder_name for this module
    module = get_module(db, module_id)

    # 2. Build a safe user‐folder using first and last name
    #    e.g. "john_doe". Lowercase, spaces→underscores.
    user_folder = f"{current_user.first}_{current_user.last}" \
        .strip().replace(" ", "_").lower()

    # 3. Resolve absolute path and ensure directory exists
    submission_dir = (
        Path(LEARNING_MODULES_ROOT)
        .joinpath(module["folder_name"], "submissions", user_folder)
        .resolve()
    )
    submission_dir.mkdir(parents=True, exist_ok=True)

    # 4. Sanitize filename and write file
    filename = os.path.basename(file.filename)
    dest_path = submission_dir / filename

    try:
        content = await file.read()
        dest_path.write_bytes(content)
    except Exception as e:
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            f"Failed to save file: {e}"
        )

    # 5. Record the submission in the database
    #    We store the absolute path; adjust if you prefer a relative one.
    record = submit_assignment(
        db,
        current_user.id,
        module_id,
        str(dest_path)
    )
    return AssignmentRead(**record)

@router.get(
    "",
    response_model=List[AssignmentRead],
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_list_module_assignments(
    module_id: int,
    db: Session = Depends(get_db)
):
    """Admin: List all submissions for a module."""
    rows = list_module_assignments(db, module_id)
    return [AssignmentRead(**r) for r in rows]

@router.get(
    "/{user_id}",
    response_model=AssignmentRead,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_get_user_assignment(
    module_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Admin: Fetch one user’s submission."""
    row = get_user_assignment(db, module_id, user_id)
    return AssignmentRead(**row)

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_delete_assignment(
    module_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Admin: Delete a user’s submission record."""
    delete_assignment(db, module_id, user_id)


from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user
from app.db.database import get_db
from app.db.schemas.assignment import AssignmentRead
from app.crud.assignment import get_user_assignment


@router.get(
    "/me",
    response_model=AssignmentRead,
    summary="Get my submission for a module"
)
def api_get_my_assignment(
    module_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return the current user’s assignment for the given module.
    Raises 404 if none exists.
    """
    return get_user_assignment(db, module_id, current_user.id)

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import require_roles, get_current_user
from app.db.database import get_db
from app.db.schemas.progress import UserProgressRead, UserProgressUpdate
from app.crud.progress import update_user_progress


@router.post(
    "/{user_id}/validate",
    response_model=UserProgressRead,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_validate_submission(
    module_id: int,
    user_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Admin: Mark a user's submission validated.
    Updates user_progress status to 'validated' and records the validator.
    """
    update_data = UserProgressUpdate(status="validated")
    row = update_user_progress(
        db,
        user_id,
        module_id,
        update_data,
        current_user.id
    )
    return UserProgressRead(**row)
