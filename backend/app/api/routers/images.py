# images router for listing images associated with a keyword
# This router provides an endpoint to list images associated with a keyword.

from fastapi import APIRouter, Depends

from app.api.auth.auth_dependencies import get_current_user
from app.crud.images import list_images_for_keyword
from app.db.schemas.images import ImageList
from app.db.database import engine

router = APIRouter(
    prefix="/definitions",
    tags=["Definitions"],
    dependencies=[Depends(get_current_user)]
)

@router.get("/{keyword}/images", response_model=ImageList)
def list_images(keyword: str):
    images = list_images_for_keyword(keyword, engine)
    return ImageList(images=images)
