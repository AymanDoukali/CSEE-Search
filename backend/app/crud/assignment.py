# ---- app/crud/assignment.py ----
import os
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models import (
    user_assignments, modules, users
)
from app.db.schemas.assignment import AssignmentRead

def submit_assignment(
    db: Session,
    user_id: int,
    module_id: int,
    file_path: str
) -> dict:
    """
    Record a user's submission.
    Allows multiple submissions per user per module.
    """
    # Ensure user & module exist
    if not db.execute(select(users).where(users.c.id == user_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if not db.execute(select(modules).where(modules.c.id == module_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    # Insert new record (no deletion of previous submissions)
    result = db.execute(
        user_assignments.insert()
        .values(
            user_id=user_id,
            module_id=module_id,
            file_path=file_path
        )
        .returning(*user_assignments.c)
    )
    db.commit()
    return result.mappings().first()

def list_module_assignments(
    db: Session,
    module_id: int
) -> list[dict]:
    """
    Fetch all submissions for a module.
    """
    # Verify module exists
    if not db.execute(select(modules).where(modules.c.id == module_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    stmt = select(user_assignments).where(
        user_assignments.c.module_id == module_id
    )
    return db.execute(stmt).mappings().all()

def get_user_assignment(
    db: Session,
    module_id: int,
    user_id: int
) -> dict | None:
    """
    Fetch one user's submission for a module.
    Returns the most recent submission if multiple exist.
    Returns None if not found.
    """
    stmt = select(user_assignments).where(
        user_assignments.c.module_id == module_id,
        user_assignments.c.user_id == user_id
    ).order_by(user_assignments.c.submitted_at.desc())

    print(f"Fetching assignment for user {user_id} in module {module_id}")
    print(f"SQL: {stmt}")
    result = db.execute(stmt).mappings().all()
    print(result)
    return result

def list_user_assignments(
    db: Session,
    user_id: int,
    module_id: int | None = None
) -> list[dict]:
    """
    Fetch all assignments for a user.
    If module_id is provided, filter by that module.
    """
    # Verify user exists
    if not db.execute(select(users).where(users.c.id == user_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

    stmt = select(user_assignments).where(
        user_assignments.c.user_id == user_id
    )
    
    # If module_id is provided, filter by it
    if module_id is not None:
        # Verify module exists
        if not db.execute(select(modules).where(modules.c.id == module_id)).first():
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")
        stmt = stmt.where(user_assignments.c.module_id == module_id)

    return db.execute(stmt).mappings().all()

def delete_assignment(
    db: Session,
    module_id: int,
    user_id: int
) -> None:
    """
    Delete a submission record and associated files.
    """
    stmt = select(user_assignments).where(
        user_assignments.c.module_id == module_id,
        user_assignments.c.user_id == user_id
    )
    assignments = db.execute(stmt).mappings().all()
    if not assignments:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Submission not found")
    
    # Delete all files in the user's assignment folder
    
    # Get user and module info to construct proper path
    user = db.execute(select(users).where(users.c.id == user_id)).first()
    module = db.execute(select(modules).where(modules.c.id == module_id)).first()
    
    if user and module:
        # Construct assignment folder path: learning_root_path/module_title/user_id/
        assignment_dir = os.path.join(
            os.path.abspath(os.getenv("LEARNING_MODULES_ROOT", "../../../src/Learning")),
            module.folder_name,
            "submissions",
            user.first + "_" + user.last,
        )
        
        if os.path.exists(assignment_dir):
            try:
                for file in os.listdir(assignment_dir):
                    file_to_delete = os.path.join(assignment_dir, file)
                    if os.path.isfile(file_to_delete):
                        os.remove(file_to_delete)
            except OSError:
                pass  # Continue even if file deletion fails
    
    # Delete database records
    db.execute(
        delete(user_assignments).where(
            user_assignments.c.module_id == module_id,
            user_assignments.c.user_id == user_id
        )
    )
    db.commit()
