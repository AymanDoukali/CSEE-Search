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
    Record (or overwrite) a user's submission.
    Deletes any existing record, then inserts a new one.
    """
    # Ensure user & module exist
    if not db.execute(select(users).where(users.c.id == user_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if not db.execute(select(modules).where(modules.c.id == module_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    # Remove old submission if present
    db.execute(
        delete(user_assignments).where(
            user_assignments.c.user_id == user_id,
            user_assignments.c.module_id == module_id
        )
    )

    # Insert new record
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
) -> dict:
    """
    Fetch one user’s submission for a module.
    """
    stmt = select(user_assignments).where(
        user_assignments.c.module_id == module_id,
        user_assignments.c.user_id == user_id
    )
    row = db.execute(stmt).mappings().first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Submission not found")
    return row

def delete_assignment(
    db: Session,
    module_id: int,
    user_id: int
) -> None:
    """
    Delete a submission record.
    """
    stmt = select(user_assignments).where(
        user_assignments.c.module_id == module_id,
        user_assignments.c.user_id == user_id
    )
    if not db.execute(stmt).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Submission not found")
    db.execute(
        delete(user_assignments).where(
            user_assignments.c.module_id == module_id,
            user_assignments.c.user_id == user_id
        )
    )
    db.commit()
