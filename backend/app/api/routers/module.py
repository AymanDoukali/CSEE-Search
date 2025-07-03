# app/api/v1/routers/module.py

import mimetypes
import os
from pathlib import Path
from fastapi import APIRouter, Depends, status
from fastapi.responses import FileResponse
from typing import List

from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.db.schemas.module import (
    ModuleCreate, ModuleRead, ModuleUpdate
)
from app.crud.module import (
    create_module, get_module_file_path, list_available_modules, list_modules,
    get_module, update_module, delete_module
)

router = APIRouter(
    prefix="/modules",
    tags=["Modules"],
    dependencies=[Depends(get_current_user)]
)

@router.post(
    "",
    response_model=ModuleRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_create_module(
    module_in: ModuleCreate,
    db: Session = Depends(get_db)
):
    """Admin: Create a new learning module."""
    row = create_module(db, module_in)
    return ModuleRead(**row)

@router.get(
    "",
    response_model=List[ModuleRead]
)
def api_list_modules(db: Session = Depends(get_db)):
    """List all modules (admins can see all; users see filtered via business logic later)."""
    rows = list_modules(db)
    return [ModuleRead(**r) for r in rows]

@router.get(
    "/available",
    response_model=List[ModuleRead],
    summary="List modules available to the current user"
)
def api_list_available_modules(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return modules the user may access:
      - Filters by métier assignment and prerequisite completion.
    """
    rows = list_available_modules(db, current_user)
    return [ModuleRead(**r) for r in rows]

@router.get(
    "/{module_id}",
    response_model=ModuleRead
)
def api_get_module(
    module_id: int,
    db: Session = Depends(get_db)
):
    """Get details of a single module."""
    row = get_module(db, module_id)
    return ModuleRead(**row)

@router.patch(
    "/{module_id}",
    response_model=ModuleRead,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_update_module(
    module_id: int,
    module_in: ModuleUpdate,
    db: Session = Depends(get_db)
):
    """Admin: Update an existing module."""
    row = update_module(db, module_id, module_in)
    return ModuleRead(**row)

@router.delete(
    "/{module_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_delete_module(
    module_id: int,
    db: Session = Depends(get_db)
):
    """Admin: Delete a module and all its associations."""
    delete_module(db, module_id)


# app/api/v1/routers/module.py

from fastapi import Depends, status
from typing import List

from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import require_roles
from app.db.database import get_db
from app.db.schemas.module import ModuleRead, PrerequisiteCreate
from app.crud.module import (
    list_module_prerequisites,
    add_module_prerequisite,
    remove_module_prerequisite
)

# … existing `router = APIRouter…` setup …

@router.get(
    "/{module_id}/prerequisites",
    response_model=List[ModuleRead],
    dependencies=[Depends(get_current_user)]
)
def api_list_prerequisites(
    module_id: int,
    db: Session = Depends(get_db)
):
    """
    Admin: List all prerequisite modules for the given module.
    """
    rows = list_module_prerequisites(db, module_id)
    return [ModuleRead(**r) for r in rows]

@router.post(
    "/{module_id}/prerequisites",
    response_model=List[ModuleRead],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_add_prerequisite(
    module_id: int,
    data: PrerequisiteCreate,
    db: Session = Depends(get_db)
):
    """
    Admin: Add a prerequisite relationship.
    Returns the updated list of prerequisites.
    """
    rows = add_module_prerequisite(db, module_id, data.required_module_id)
    return [ModuleRead(**r) for r in rows]

@router.delete(
    "/{module_id}/prerequisites/{required_module_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_remove_prerequisite(
    module_id: int,
    required_module_id: int,
    db: Session = Depends(get_db)
):
    """
    Admin: Remove a prerequisite from a module.
    """
    remove_module_prerequisite(db, module_id, required_module_id)


# … existing imports above …
from fastapi import Depends, status
from typing import List

from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import require_roles
from app.db.database import get_db
from app.db.schemas.module import (
    ModuleMetierAssign, MetierRead
)
from app.crud.module import (
    list_module_metiers,
    add_module_metier,
    remove_module_metier
)

# … existing `router = APIRouter…` setup …

@router.get(
    "/{module_id}/metiers",
    response_model=List[MetierRead],
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_list_module_metiers(
    module_id: int,
    db: Session = Depends(get_db)
):
    """
    Admin: List all métiers assigned to the specified module.
    """
    records = list_module_metiers(db, module_id)
    return [MetierRead(**r) for r in records]

@router.post(
    "/{module_id}/metiers",
    response_model=List[MetierRead],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_add_metier(
    module_id: int,
    data: ModuleMetierAssign,
    db: Session = Depends(get_db)
):
    """
    Admin: Assign a métier to a module.
    Returns the updated list of métiers.
    """
    records = add_module_metier(db, module_id, data.metier_id)
    return [MetierRead(**r) for r in records]

@router.delete(
    "/{module_id}/metiers/{metier_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_remove_metier(
    module_id: int,
    metier_id: int,
    db: Session = Depends(get_db)
):
    """
    Admin: Unassign a métier from a module.
    """
    remove_module_metier(db, module_id, metier_id)

from fastapi import Depends
from typing import List
from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user
from app.db.database import get_db
from app.crud.module import list_module_files
from fastapi import APIRouter


@router.get(
    "/{module_id}/files",
    response_model=List[str],
    summary="List files in a module (with access control)"
)
def api_list_module_files(
    module_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return all resource file URLs for the specified module,
    only if the user meets metier & prerequisite requirements.
    """
    return list_module_files(db, current_user, module_id)

@router.get(
    "/{module_id}/files/{filename}",
    response_class=FileResponse,
    summary="Download a module file (protected)"
)
def api_download_module_file(
    module_id: int,
    filename: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Serve the requested file only if:
      1. The user is authenticated (get_current_user).
      2. The user is authorized for this module.
    """
    path = get_module_file_path(db, current_user, module_id, filename)
    safe_name = os.path.basename(filename)
    return FileResponse(path, media_type="application/octet-stream", filename=safe_name, status_code=status.HTTP_200_OK)

@router.get(
    "/{module_id}/files/{filename}/view",
    response_class=FileResponse,
    summary="View a module file inline in the browser"
)
def api_view_module_file(
    module_id: int,
    filename: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Serve the file so that the browser will display it inline if possible.
    - No 'attachment' Content-Disposition header is sent.
    - Browser will open PDFs/images/text in-page; user can still click Save/Download.
    """
    # 1. Verify access & get absolute path + original filename
    path = get_module_file_path(db, current_user, module_id, filename)
    safe_name = os.path.basename(filename)
    # 2. Determine MIME type (e.g. application/pdf, image/png, text/plain)
    mime_type, _ = mimetypes.guess_type(path)

    print(f"\n\n\n\n {mime_type} \n\n\n\n")
    if not mime_type:
        mime_type = "application/octet-stream"

    # 3. Return FileResponse WITHOUT an 'attachment' header
    #    By default, FileResponse sets Content-Disposition to inline when no filename param is given
    return FileResponse(
        path,
        media_type=mime_type,
        headers={
            "Content-Disposition": f'inline; filename="{safe_name}"'
        }
    )