import os
from sqlalchemy import select
from sqlalchemy.engine import Engine
from fastapi import HTTPException

from app.db.models import objets
from app.db.database import IMAGE_ROOT

def list_images_for_keyword(keyword: str, engine: Engine) -> list[str]:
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
    # return full URLs or paths
    return [f"/images/{keyword}/{fname}" for fname in files]