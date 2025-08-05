# app/crud/module.py

import os
from sqlalchemy import select, insert, update, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models import modules
from app.db.schemas.module import ModuleCreate, ModuleUpdate

def create_module(db: Session, data: ModuleCreate) -> dict:
    """
    Insert a new module into the database and create its folder.
    Raises 400 if title or folder_name already exist.
    """
    new_mod = data.dict()
    try:
        result = db.execute(
            modules.insert()
                   .values(**new_mod)
                   .returning(*modules.c)
        )
        db.commit()
        
        # Create the module folder
        folder_name = new_mod.get("folder_name")
        if folder_name:
            LEARNING_MODULES_ROOT = os.getenv("LEARNING_MODULES_ROOT", "../../../src/Learning")
            folder_path = os.path.join(os.path.abspath(LEARNING_MODULES_ROOT), folder_name)
            os.makedirs(folder_path, exist_ok=True)
        
    except IntegrityError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Module title or folder_name already exists"
        )
    return result.mappings().first()

def list_modules(db: Session) -> list[dict]:
    """
    Return all modules, each with its prerequisites and metiers.
    """
    module_rows = db.execute(select(modules)).mappings().all()
    result = []
    for mod in module_rows:
        module_id = mod["id"]

        # Prerequisites
        prereq_stmt = (
            select(modules)
            .select_from(
                module_prerequisites.join(
                    modules,
                    module_prerequisites.c.required_module_id == modules.c.id
                )
            )
            .where(module_prerequisites.c.module_id == module_id)
        )
        prerequisites = db.execute(prereq_stmt).mappings().all()

        # Metiers
        metier_stmt = (
            select(metier)
            .select_from(
                module_metiers.join(
                    metier,
                    module_metiers.c.metier_id == metier.c.id
                )
            )
            .where(module_metiers.c.module_id == module_id)
        )
        metiers = db.execute(metier_stmt).mappings().all()

        mod_dict = dict(mod)
        mod_dict["prerequisites"] = prerequisites
        mod_dict["metiers"] = metiers
        result.append(mod_dict)
    return result

def get_module(db: Session, module_id: int) -> dict:
    """
    Fetch a single module by ID, including its prerequisites and metiers.
    Raises 404 if not found.
    """
    # Fetch module
    stmt = select(modules).where(modules.c.id == module_id)
    row = db.execute(stmt).mappings().first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    # Fetch prerequisites
    prereq_stmt = (
        select(modules)
        .select_from(
            module_prerequisites.join(
                modules,
                module_prerequisites.c.required_module_id == modules.c.id
            )
        )
        .where(module_prerequisites.c.module_id == module_id)
    )
    prerequisites = db.execute(prereq_stmt).mappings().all()

    # Fetch metiers
    metier_stmt = (
        select(metier)
        .select_from(
            module_metiers.join(
                metier,
                module_metiers.c.metier_id == metier.c.id
            )
        )
        .where(module_metiers.c.module_id == module_id)
    )
    metiers = db.execute(metier_stmt).mappings().all()

    # Combine all details
    result = dict(row)
    result["prerequisites"] = prerequisites
    result["metiers"] = metiers
    return result

def update_module(db: Session, module_id: int, data: ModuleUpdate) -> dict:
    """
    Apply partial updates to a module.
    Raises 404 if module not found.
    """
    stmt = select(modules).where(modules.c.id == module_id)
    if not db.execute(stmt).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    update_data = {k: v for k, v in data.dict().items() if v is not None}
    if update_data:
        db.execute(
            update(modules)
            .where(modules.c.id == module_id)
            .values(**update_data)
        )
        db.commit()

    return db.execute(stmt).mappings().first()

def delete_module(db: Session, module_id: int) -> None:
    """
    Delete a module and its associated folder.
    Cascades will clear related prerequisites/metiers/progress.
    """
    stmt = select(modules).where(modules.c.id == module_id)
    module_row = db.execute(stmt).mappings().first()
    if not module_row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")
    
    # Get folder name before deletion
    folder_name = module_row.get("folder_name")
    
    # Delete from database
    db.execute(delete(modules).where(modules.c.id == module_id))
    db.commit()
    
    # Delete the module folder if it exists
    if folder_name:
        LEARNING_MODULES_ROOT = os.getenv("LEARNING_MODULES_ROOT", "../../../src/Learning")
        folder_path = os.path.join(os.path.abspath(LEARNING_MODULES_ROOT), folder_name)
        if os.path.exists(folder_path):
            import shutil
            shutil.rmtree(folder_path)

# app/crud/module.py

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models import modules, module_prerequisites
from app.db.schemas.module import PrerequisiteCreate

def list_module_prerequisites(db: Session, module_id: int) -> list[dict]:
    """
    Return all modules that are prerequisites for `module_id`.
    Raises 404 if the base module does not exist.
    """
    # Verify module exists
    if not db.execute(select(modules).where(modules.c.id == module_id)).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    # Join through module_prerequisites to fetch details of required modules
    stmt = (
        select(modules)
        .select_from(
            module_prerequisites.join(
                modules,
                module_prerequisites.c.required_module_id == modules.c.id
            )
        )
        .where(module_prerequisites.c.module_id == module_id)
    )
    return db.execute(stmt).mappings().all()

def add_module_prerequisite(
    db: Session,
    module_id: int,
    required_module_id: int
) -> list[dict]:
    """
    Insert a prerequisite link: module_id → required_module_id.
    - Prevents self-dependency.
    - Raises 404 if either module is missing.
    - Raises 400 if relationship already exists.
    """
    # No self-dependency
    if module_id == required_module_id:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "A module cannot require itself"
        )

    # Verify both modules exist
    for mid in (module_id, required_module_id):
        if not db.execute(select(modules).where(modules.c.id == mid)).first():
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                f"Module ID {mid} not found"
            )

    # Attempt insertion
    try:
        db.execute(
            module_prerequisites.insert().values(
                module_id=module_id,
                required_module_id=required_module_id
            )
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Prerequisite relationship already exists"
        )

    # Return updated list
    return list_module_prerequisites(db, module_id)

def remove_module_prerequisite(
    db: Session,
    module_id: int,
    required_module_id: int
) -> None:
    """
    Delete the prerequisite link between two modules.
    Raises 404 if the relationship is not found.
    """
    # Check existence
    stmt = select(module_prerequisites).where(
        module_prerequisites.c.module_id == module_id,
        module_prerequisites.c.required_module_id == required_module_id
    )
    if not db.execute(stmt).first():
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Prerequisite relationship not found"
        )

    # Perform deletion
    db.execute(
        module_prerequisites.delete().where(
            module_prerequisites.c.module_id == module_id,
            module_prerequisites.c.required_module_id == required_module_id
        )
    )
    db.commit()


# -- at top of file --
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models import modules, module_metiers, metier
from app.db.schemas.module import ModuleMetierAssign

def list_module_metiers(db: Session, module_id: int) -> list[dict]:
    """
    Return all métiers assigned to the module.
    Raises 404 if the module does not exist.
    """
    # Verify module exists
    if not db.execute(
        select(modules).where(modules.c.id == module_id)
    ).first():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    # Join module_metiers → metier to fetch métier details
    stmt = (
        select(metier)
        .select_from(
            module_metiers.join(
                metier,
                module_metiers.c.metier_id == metier.c.id
            )
        )
        .where(module_metiers.c.module_id == module_id)
    )
    return db.execute(stmt).mappings().all()

def add_module_metier(
    db: Session,
    module_id: int,
    metier_id: int
) -> list[dict]:
    """
    Assign a métier to a module.
    - Raises 404 if module or métier missing.
    - Raises 400 if already assigned.
    """
    # Existence checks
    for table, key in ((modules, module_id), (metier, metier_id)):
        if not db.execute(
            select(table).where(table.c.id == key)
        ).first():
            raise HTTPException(
                status.HTTP_404_NOT_FOUND,
                f"{table.name[:-1].capitalize()} ID {key} not found"
            )

    try:
        db.execute(
            module_metiers.insert().values(
                module_id=module_id,
                metier_id=metier_id
            )
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Métier already assigned to module"
        )

    # Return updated list
    return list_module_metiers(db, module_id)

def remove_module_metier(
    db: Session,
    module_id: int,
    metier_id: int
) -> None:
    """
    Remove a métier restriction from a module.
    Raises 404 if the assignment does not exist.
    """
    stmt = select(module_metiers).where(
        module_metiers.c.module_id == module_id,
        module_metiers.c.metier_id == metier_id
    )
    if not db.execute(stmt).first():
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "Métier assignment not found"
        )

    db.execute(
        module_metiers.delete().where(
            module_metiers.c.module_id == module_id,
            module_metiers.c.metier_id == metier_id
        )
    )
    db.commit()

from sqlalchemy import (
    select, exists, and_, or_, not_
)
from sqlalchemy.orm import Session

from fastapi import HTTPException, status

from app.db.models import (
    modules,
    module_metiers,
    module_prerequisites,
    user_progress
)


def list_available_modules(db: Session, user) -> list[dict]:
    """
    Fetch all modules that the user is allowed to access:
      - Admins can access all modules
      - For regular users:
        - If module has assigned métiers: user's metier must be included
        - If module has no assigned métiers: any user meeting prerequisites can access
        - User must have validated all prerequisite modules
    """
    # If user is admin, return all modules
    if user.role == "admin":
        return db.execute(select(modules)).mappings().all()

    # Regular user logic
    m = modules
    mm = module_metiers
    p = module_prerequisites
    up = user_progress

    # 1. Metier filter: either module has no metiers OR user's metier is included
    has_metiers = exists(
        select(1).where(mm.c.module_id == m.c.id)
    )
    
    user_metier_matches = exists(
        select(1)
        .select_from(mm.join(metier, mm.c.metier_id == metier.c.id))
        .where(
            mm.c.module_id == m.c.id,
            metier.c.name == user.metier
        )
    )
    
    metier_ok = or_(
        not_(has_metiers),  # No metiers assigned to module
        user_metier_matches  # User's metier matches assigned metiers
    )

    # 2. Prerequisite filter: no unmet prerequisites exist
    unmet_prereq_exists = exists(
        select(1).where(
            p.c.module_id == m.c.id,
            not_(
                exists(
                    select(1).where(
                        and_(
                            up.c.module_id == p.c.required_module_id,
                            up.c.user_id == user.id,
                            up.c.status == "validated"
                        )
                    )
                )
            )
        )
    )

    # 3. Final query: modules satisfying both conditions
    stmt = (
        select(m)
        .where(
            metier_ok,
            not_(unmet_prereq_exists)
        )
    )

    return db.execute(stmt).mappings().all()

from fastapi import HTTPException, status
from sqlalchemy import select, exists, and_, or_, not_
from sqlalchemy.orm import Session
import os

from app.db.models import modules, module_metiers, module_prerequisites, user_progress

LEARNING_MODULES_ROOT = os.getenv("LEARNING_MODULES_ROOT", "../../../src/Learning")

def list_module_files(db: Session, user, module_id: int) -> list[str]:
    """
    Return URL paths for all files in a module’s folder,
    after verifying the user may access that module.
    """
    # 1. Check metier & prerequisites via same logic as list_available_modules
    from app.crud.module import list_available_modules
    import os

    allowed_ids = {m["id"] for m in list_available_modules(db, user)}
    if module_id not in allowed_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this module’s files"
        )

    # 2. Fetch folder_name
    row = db.execute(
        select(modules.c.folder_name)
        .where(modules.c.id == module_id)
    ).mappings().first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    folder = row["folder_name"]
    dir_path = os.path.join(LEARNING_MODULES_ROOT, folder)

    # 3. Ensure directory exists
    if not os.path.isdir(dir_path):
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail=f"No files found for module '{folder}'"
        )

    # 4. List files
    files = [
        fname for fname in os.listdir(dir_path)
        if os.path.isfile(os.path.join(dir_path, fname))
    ]

    # 5. Build URL paths
    #return [f"/files/{folder}/{fname}" for fname in files]
    return [f"{fname}" for fname in files]

def get_module_file_path(
    db: Session,
    user,
    module_id: int,
    filename: str
) -> str:
    """
    1. Check that `module_id` is in the user’s available list.
    2. Fetch folder_name from the modules table.
    3. Build the absolute path and verify the file exists.
    Raises 403 if access denied, 404 if not found.
    """
    allowed = {m["id"] for m in list_available_modules(db, user)}
    if module_id not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this module’s files"
        )

    row = db.execute(
        select(modules.c.folder_name)
        .where(modules.c.id == module_id)
    ).mappings().first()
    if not row:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Module not found")

    folder = row["folder_name"]
    file_path = os.path.join(LEARNING_MODULES_ROOT, folder, filename)
    if not os.path.isfile(file_path):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "File not found")

    return file_path