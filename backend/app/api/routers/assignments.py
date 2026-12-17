import os
from pathlib import Path
from fastapi import (
    APIRouter, Depends, UploadFile, File,
    HTTPException, status
)
from fastapi.responses import FileResponse
from typing import List
from sqlalchemy.orm import Session

from app.api.auth.auth_dependencies import get_current_user, require_roles
from app.db.database import get_db
from app.db.schemas.assignment import AssignmentRead
from app.db.schemas.progress import UserProgressRead, UserProgressUpdate
from app.crud.assignment import (
    submit_assignment, list_module_assignments,
    get_user_assignment, delete_assignment, list_user_assignments
)
from app.crud.module import get_module  # to fetch folder_name
from app.crud.progress import update_user_progress

LEARNING_MODULES_ROOT = os.getenv("LEARNING_MODULES_ROOT", "../../../../src/Learning")

router = APIRouter(
    prefix="/api/modules/{module_id}/assignments",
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

    # 6. Patch the user progress to set status to 'submitted'
    update_user_progress(
        db,
        current_user.id,
        module_id,
        UserProgressUpdate(status="submitted"),
        current_user.id  # Assuming the user is submitting themselves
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
    response_model=List[AssignmentRead],
    dependencies=[Depends(require_roles(["admin"]))]
)
def api_get_user_assignment(
    module_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Admin: Fetch one user’s submission."""
    row = get_user_assignment(db, module_id, user_id)
    return [AssignmentRead(**r) for r in row] if row else []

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


@router.get(
    "/me/all",
    response_model=List[AssignmentRead],
    summary="Get all my assignments for this module"
)
def api_get_my_assignments(
    module_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all assignments for the current user in the specified module."""
    rows = list_user_assignments(db, current_user.id, module_id)
    return [AssignmentRead(**r) for r in rows]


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
    print("helloooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo")
    row = get_user_assignment(db, module_id, current_user.id)
    if not row:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return AssignmentRead(**row)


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


@router.get(
    "/me/download",
    response_class=FileResponse,
    summary="Download my assignment file"
)
def api_download_my_assignment(
    module_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    User: Download their own assignment file for a module.
    Returns the most recent submission if multiple exist.
    """
    row = get_user_assignment(db, module_id, current_user.id)
    if not row:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    file_path = Path(row["file_path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Assignment file not found on disk")
    
    return FileResponse(
        path=str(file_path),
        filename=file_path.name,
        media_type='application/octet-stream'
    )


@router.get(
    "/{user_id}/download",
    response_class=FileResponse,
    dependencies=[Depends(require_roles(["admin"]))],
    summary="Download user's assignment file (admin only)"
)
def api_download_user_assignment(
    module_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Admin: Download any user's assignment file for a module.
    Returns the most recent submission if multiple exist.
    """
    row = get_user_assignment(db, module_id, user_id)
    if not row:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    file_path = Path(row["file_path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Assignment file not found on disk")
    
    return FileResponse(
        path=str(file_path),
        filename=file_path.name,
        media_type='application/octet-stream'
    )

# last update

@router.get(
    "/{user_id}/files",
    response_model=List[dict],
    dependencies=[Depends(require_roles(["admin"]))],
    summary="Get all files in a user's submission folder (admin only)"
)
def api_get_user_submission_files(
    module_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Admin: Retrieve all files stored in a specific user's submission folder for a module.
    
    Returns a list of file information including:
    - filename: The name of the file
    - file_path: The relative path from the module root
    - file_size: Size of the file in bytes
    - modified_at: Last modification timestamp
    - is_directory: Whether the item is a directory
    
    Args:
        module_id (int): The ID of the module
        user_id (int): The ID of the user whose files to retrieve
        db: Database session (from dependency)
    
    Returns:
        List[dict]: List of file information dictionaries
        
    Raises:
        HTTPException: 404 if module, user, or submission folder not found
        HTTPException: 500 if file system access fails
    """
    try:
        # 1. Fetch the module to get folder_name
        module = get_module(db, module_id)
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        # 2. Get user information to build folder path
        from app.crud.users import get_user_by_id
        user = get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # 3. Build user folder path using first and last name
        user_folder = f"{user['first']}_{user['last']}" \
            .strip().replace(" ", "_").lower()

        # 4. Construct the submission directory path
        submission_dir = (
            Path(LEARNING_MODULES_ROOT)
            .joinpath(module["folder_name"], "submissions", user_folder)
            .resolve()
        )

        # 5. Check if the submission directory exists
        if not submission_dir.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No submission folder found for user {user['first']} {user['last']} in this module"
            )
        
        # 6. Collect all files and directories in the submission folder
        files_info = []
        for item in submission_dir.iterdir():
            try:
                print(f"Processing item: {item}")
                stat_info = item.stat()
                relative_path = item.relative_to(os.path.abspath(LEARNING_MODULES_ROOT))

                files_info.append({
                    "filename": item.name,
                    "file_path": str(relative_path), #.replace("\\", "/"),
                    "file_size": stat_info.st_size if item.is_file() else 0,
                    "modified_at": stat_info.st_mtime,
                })
            except (OSError, PermissionError):
                # Skip files that can't be accessed
                continue

        # 7. Sort files by modification time (newest first)
        files_info.sort(key=lambda x: x["modified_at"], reverse=True)
        
        return files_info

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve files: {str(e)}"
        )


@router.get(
    "/{user_id}/files/{filename:path}",
    response_class=FileResponse,
    dependencies=[Depends(require_roles(["admin"]))],
    summary="Download a specific file from a user's submission folder (admin only)"
)
def api_download_user_submission_file(
    module_id: int,
    user_id: int,
    filename: str,
    db: Session = Depends(get_db)
):
    """
    Admin: Download a specific file from any user's submission folder for a module.
    
    This endpoint allows administrators to download any file from any user's
    submission folder. The filename parameter supports nested paths for files
    in subdirectories.
    
    Args:
        module_id (int): The ID of the module
        user_id (int): The ID of the user whose file to download
        filename (str): The name of the file to download (supports nested paths)
        db: Database session (from dependency)
    
    Returns:
        FileResponse: The requested file for download
        
    Raises:
        HTTPException: 404 if module, user, folder, or file not found
        HTTPException: 400 if filename contains invalid characters
        HTTPException: 403 if trying to access files outside the user's folder
        HTTPException: 500 if file system access fails
    """
    try:
        # 1. Validate filename to prevent directory traversal attacks
        if ".." in filename or filename.startswith("/") or filename.startswith("\\"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid filename: directory traversal not allowed"
            )

        # 2. Fetch the module to get folder_name
        module = get_module(db, module_id)
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        # 3. Get user information to build folder path
        from app.crud.users import get_user_by_id
        user = get_user_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # 4. Build user folder path using first and last name
        user_folder = f"{user['first']}_{user['last']}" \
            .strip().replace(" ", "_").lower()

        # 5. Construct the submission directory path
        submission_dir = (
            Path(LEARNING_MODULES_ROOT)
            .joinpath(module["folder_name"], "submissions", user_folder)
            .resolve()
        )

        # 6. Construct the full file path
        file_path = (submission_dir / filename).resolve()

        # 7. Security check: ensure the resolved path is within the submission directory
        try:
            file_path.relative_to(submission_dir)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: file is outside user's submission folder"
            )

        # 8. Check if file exists and is actually a file (not a directory)
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        if not file_path.is_file():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Path is not a file"
            )

        # 9. Determine appropriate media type based on file extension
        media_type = 'application/octet-stream'
        file_extension = file_path.suffix.lower()
        
        # Common media types for educational content
        media_type_mapping = {
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.zip': 'application/zip',
            '.rar': 'application/x-rar-compressed',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif'
        }
        
        media_type = media_type_mapping.get(file_extension, media_type)

        # 10. Return the file as a download response with user context in filename
        original_filename = file_path.name
        user_context_filename = f"{user['first']}_{user['last']}_{original_filename}"

        return FileResponse(
            path=str(file_path),
            filename=user_context_filename,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{user_context_filename}"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to download file: {str(e)}"
        )