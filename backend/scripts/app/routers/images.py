# images router for listing images associated with a keyword
# This router provides an endpoint to list images associated with a keyword.

from fastapi import APIRouter, HTTPException
from typing import List
import os
from app.database import IMAGE_ROOT, engine
from sqlalchemy import select
from app.models import objets

router = APIRouter()

@router.get("/definitions/{keyword}/images", response_model=List[str])
def list_images(keyword: str):
    with engine.connect() as conn:
        row = conn.execute(
            select(objets.c.dossier).where(objets.c.objet == keyword)
        ).first()
    if not row:
        raise HTTPException(404, f"Object '{keyword}' not found")
    if not row.dossier:
        raise HTTPException(404, f"No image folder for '{keyword}'")

    dir_path = os.path.join(IMAGE_ROOT, keyword)
    if not os.path.isdir(dir_path):
        raise HTTPException(404, f"No image folder on disk for '{keyword}'")

    files = [
        fname for fname in os.listdir(dir_path)
        if os.path.isfile(os.path.join(dir_path, fname))
           and fname.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))
    ]
    return [f"/images/{keyword}/{fname}" for fname in files]
