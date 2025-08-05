import datetime
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models import user_progress, modules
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
        new_values["submitted_at"] = datetime.datetime.now()
    elif data.status == "validated":
        new_values["date_of_validation"] = datetime.datetime.now()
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

def create_user_progress(db, user_id, module_id, data):
    # Check if a record already exists for this user_id and module_id
    existing = db.execute(
        select(user_progress).where(
            user_progress.c.user_id == user_id,
            user_progress.c.module_id == module_id
        )
    ).mappings().first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Progress record for this user and module already exists"
        )
    # Insert the new record
    insert_stmt = user_progress.insert().values(
        user_id=user_id,
        module_id=module_id,
        started_at=datetime.datetime.now(),
        **data.dict()
    )
    result = db.execute(insert_stmt)
    db.commit()
    # Get the new record's ID
    new_id = result.inserted_primary_key[0]
    # Fetch the full row
    select_stmt = select(user_progress).where(user_progress.c.id == new_id)
    row = db.execute(select_stmt).mappings().first()
    return row

def list_all_user_progress(db: Session) -> list[dict]:
    """
    Return all progress records for all users across all modules.
    """
    from app.db.models import users 
    from sqlalchemy.orm import aliased

    validator = aliased(users)

    stmt = select(
        users.c.first,
        users.c.last,
        users.c.id.label('user_id'),
        user_progress.c.module_id,
        modules.c.title.label('module_name'),
        user_progress.c.status,
        user_progress.c.date_of_validation,
        user_progress.c.validated_by,
        validator.c.first.label('validator_first'),
        validator.c.last.label('validator_last')
    ).select_from(
        user_progress
        .join(modules, user_progress.c.module_id == modules.c.id)
        .join(users, user_progress.c.user_id == users.c.id)
        .outerjoin(validator, user_progress.c.validated_by == validator.c.id)
    )
    return db.execute(stmt).mappings().all()