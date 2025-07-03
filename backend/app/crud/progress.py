from sqlalchemy import select, update
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models import user_progress
from app.db.schemas.progress import UserProgressUpdate

def list_user_progress(db: Session, user_id: int) -> list[dict]:
    """
    Return all progress records for a given user_id.
    Raises 404 if user has no records at all (optional).
    """
    stmt = select(user_progress).where(user_progress.c.user_id == user_id)
    return db.execute(stmt).mappings().all()

def get_user_module_progress(db: Session, user_id: int, module_id: int) -> dict:
    """
    Fetch a single progress record.
    Raises 404 if not found.
    """
    stmt = select(user_progress).where(
        user_progress.c.user_id == user_id,
        user_progress.c.module_id == module_id
    )
    row = db.execute(stmt).mappings().first()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Progress record not found"
        )
    return row

def update_user_progress(
    db: Session,
    user_id: int,
    module_id: int,
    data: UserProgressUpdate,
    admin_id: int
) -> dict:
    """
    Admin updates a user’s progress status.
    Sets submitted_at or validated fields as needed.
    """
    # Fetch existing row or 404
    current = get_user_module_progress(db, user_id, module_id)

    new_values = {"status": data.status}
    if data.status == "submitted":
        new_values["submitted_at"] = func.now()
    elif data.status == "validated":
        new_values["date_of_validation"] = func.now()
        new_values["validated_by"] = admin_id

    db.execute(
        update(user_progress)
        .where(
            user_progress.c.user_id == user_id,
            user_progress.c.module_id == module_id
        )
        .values(**new_values)
    )
    db.commit()
    # Return the updated record
    return get_user_module_progress(db, user_id, module_id)
