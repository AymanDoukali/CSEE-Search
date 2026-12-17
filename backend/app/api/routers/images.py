# images router for listing images associated with a keyword
# This router provides an endpoint to list images associated with a keyword.

from fastapi import APIRouter, Depends, HTTPException

from app.api.auth.auth_dependencies import get_current_user
from app.crud.images import list_images_for_keyword
from app.db.schemas.images import ImageList
from app.db.database import engine

from fastapi.responses import StreamingResponse, FileResponse
import os
import io
import zipfile
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(
    prefix="/api/definitions",
    tags=["Definitions"],
    dependencies=[Depends(get_current_user)]
)

@router.get("/{keyword}/images", response_model=ImageList)
def list_images(keyword: str):
    images = list_images_for_keyword(keyword, engine)
    return ImageList(images=images)


@router.get("/{keyword}/all-images")
def download_all_images(keyword: str):
    IMAGES_FOLDER = os.getenv("IMAGE_ROOT")
    if IMAGES_FOLDER is None:
        raise HTTPException(status_code=500, detail="IMAGE_ROOT environment variable not set")
    IMAGES_FOLDER = os.path.join(IMAGES_FOLDER, keyword)
    image_filenames = [
        f for f in os.listdir(IMAGES_FOLDER)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp'))
    ]
    if not image_filenames:
        raise HTTPException(status_code=404, detail="No images found")

    zip_stream = io.BytesIO()
    with zipfile.ZipFile(zip_stream, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename in image_filenames:
            file_path = os.path.join(IMAGES_FOLDER, filename)
            zf.write(file_path, arcname=filename)
    zip_stream.seek(0)
    return StreamingResponse(
        zip_stream,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=object_images.zip"}
    )

@router.get("/{keyword}/images/{filename}")
def get_image(keyword: str, filename: str):
    IMAGES_FOLDER = os.getenv("IMAGE_ROOT")
    file_path = os.path.join(IMAGES_FOLDER, keyword, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)