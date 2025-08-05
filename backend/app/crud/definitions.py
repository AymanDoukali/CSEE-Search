# CRUD operations for the application
# This module provides functions to interact with the database for CRUD operations

from sqlalchemy import select, insert, update, delete
from app.db.database import engine
from app.db.models import objets, mots_cles, in_refs, pt_refs, principes
import os
import dotenv

dotenv.load_dotenv()

IMAGE_ROOT = os.getenv("IMAGE_ROOT", "../../src/Images")

def get_objet_row(keyword: str):
    with engine.connect() as conn:
        stmt = select(
            objets.c.id_objet,
            objets.c.objet,
            objets.c.definition,
            objets.c.dossier
        ).where(objets.c.objet == keyword)
        return conn.execute(stmt).first()

def get_objet_id_by_mot(mot: str):
    with engine.connect() as conn:
        stmt = select(mots_cles.c.id_objet).where(mots_cles.c.mot_cle == mot)
        row = conn.execute(stmt).first()
        return row.id_objet if row else None

def list_definitions():
    with engine.connect() as conn:
        stmt = select(objets.c.objet, objets.c.definition)
        rows = conn.execute(stmt).all()
        return [{"objet": r.objet, "definition": r.definition} for r in rows]

def get_details(keyword: str):
    obj = get_objet_row(keyword)
    if not obj:
        return None
    obj_id = obj.id_objet
    with engine.connect() as conn:
        in_list = conn.execute(
            select(in_refs.c.in_ref).where(in_refs.c.id_objet == obj_id)
        ).scalars().all()
        pt_list = conn.execute(
            select(pt_refs.c.pt_ref).where(pt_refs.c.id_objet == obj_id)
        ).scalars().all()
        principes_list = conn.execute(
            select(principes.c.principe_ref).where(principes.c.id_objet == obj_id)
        ).scalars().all()
        mots_list = conn.execute(
            select(mots_cles.c.mot_cle).where(mots_cles.c.id_objet == obj_id)
        ).scalars().all()
    return {
        "objet": obj.objet,
        "definition": obj.definition,
        "dossier": obj.dossier,
        "mots_cles": mots_list,
        "in_refs": in_list,
        "pt_refs": pt_list,
        "principes": principes_list,
    }

def create_definition(defn):
    with engine.begin() as conn:
        res = conn.execute(
            insert(objets).values(
                objet=defn.objet,
                definition=defn.definition,
                dossier=defn.dossier
            )
        )
        obj_id = res.inserted_primary_key[0]
        if defn.mots_cles:
            conn.execute(
                insert(mots_cles),
                [{"mot_cle": k, "id_objet": obj_id} for k in defn.mots_cles]
            )
        if defn.in_refs:
            conn.execute(
                insert(in_refs),
                [{"in_ref": k, "id_objet": obj_id} for k in defn.in_refs]
            )
        if defn.pt_refs:
            conn.execute(
                insert(pt_refs),
                [{"pt_ref": k, "id_objet": obj_id} for k in defn.pt_refs]
            )
        if defn.principes:
            conn.execute(
                insert(principes),
                [{"principe_ref": k, "id_objet": obj_id} for k in defn.principes]
            )
        # Create a folder for the new definition if dossier is provided
        folder_path = os.path.join(os.path.abspath(IMAGE_ROOT), defn.objet)
        os.makedirs(folder_path, exist_ok=True)
    return get_details(defn.objet)

def update_definition(keyword: str, upd):
    obj = get_objet_row(keyword)
    if not obj:
        return None
    obj_id = obj.id_objet
    with engine.begin() as conn:
        # 1) update definition AND dossier
        conn.execute(
            update(objets)
            .where(objets.c.id_objet == obj_id)
            .values(
                definition = upd.definition,
                dossier    = upd.dossier
            )
        )
        # 2) clear & re‐insert all refs…
        conn.execute(delete(mots_cles).where(mots_cles.c.id_objet == obj_id))
        conn.execute(delete(in_refs).where(in_refs.c.id_objet == obj_id))
        conn.execute(delete(pt_refs).where(pt_refs.c.id_objet == obj_id))
        conn.execute(delete(principes).where(principes.c.id_objet == obj_id))
        # … same for in_refs, pt_refs, principes …
        # 3) re‐insert new lists (including mots_cles)
        if upd.mots_cles:
            conn.execute(
                insert(mots_cles),
                [{"mot_cle": k, "id_objet": obj_id} for k in upd.mots_cles]
            )
        if upd.in_refs:
            conn.execute(
                insert(in_refs),
                [{"in_ref": k, "id_objet": obj_id} for k in upd.in_refs]
            )
        if upd.pt_refs:
            conn.execute(
                insert(pt_refs),
                [{"pt_ref": k, "id_objet": obj_id} for k in upd.pt_refs]
            )
        if upd.principes:
            conn.execute(
                insert(principes),
                [{"principe_ref": k, "id_objet": obj_id} for k in upd.principes]
            )

    folder_path = os.path.join(os.path.abspath(IMAGE_ROOT), keyword)
    os.makedirs(folder_path, exist_ok=True)
    return get_details(keyword)

def patch_definition(keyword: str, patch):
    obj = get_objet_row(keyword)
    if not obj:
        return None
    obj_id = obj.id_objet
    with engine.begin() as conn:
        # 1) partial update of definition/dossier
        to_update = {}
        if patch.definition is not None:
            to_update["definition"] = patch.definition
        if patch.dossier    is not None:
            to_update["dossier"]    = patch.dossier
        if to_update:
            conn.execute(
                update(objets)
                .where(objets.c.id_objet == obj_id)
                .values(**to_update)
            )

        # 2) replace lists if provided (mots_cles, in_refs, pt_refs, principes)…
        if patch.mots_cles is not None:
            conn.execute(delete(mots_cles).where(mots_cles.c.id_objet == obj_id))
            if patch.mots_cles:
                conn.execute(
                    insert(mots_cles),
                    [{"mot_cle": k, "id_objet": obj_id} for k in patch.mots_cles]
                )
        if patch.in_refs is not None:
            conn.execute(delete(in_refs).where(in_refs.c.id_objet == obj_id))
            if patch.in_refs:
                conn.execute(
                    insert(in_refs),
                    [{"in_ref": k, "id_objet": obj_id} for k in patch.in_refs]
                )
        if patch.pt_refs is not None:
            conn.execute(delete(pt_refs).where(pt_refs.c.id_objet == obj_id))
            if patch.pt_refs:
                conn.execute(
                    insert(pt_refs),
                    [{"pt_ref": k, "id_objet": obj_id} for k in patch.pt_refs]
                )
        if patch.principes is not None:
            conn.execute(delete(principes).where(principes.c.id_objet == obj_id))
            if patch.principes:
                conn.execute(
                    insert(principes),
                    [{"principe_ref": k, "id_objet": obj_id} for k in patch.principes]
                )
            
    folder_path = os.path.join(os.path.abspath(IMAGE_ROOT), keyword)
    os.makedirs(folder_path, exist_ok=True)
    return get_details(keyword)

def delete_definition(keyword: str):
    obj = get_objet_row(keyword)
    if not obj:
        return False
    obj_id = obj.id_objet
    with engine.begin() as conn:
        conn.execute(delete(mots_cles).where(mots_cles.c.id_objet == obj_id))
        conn.execute(delete(in_refs).where(in_refs.c.id_objet == obj_id))
        conn.execute(delete(pt_refs).where(pt_refs.c.id_objet == obj_id))
        conn.execute(delete(principes).where(principes.c.id_objet == obj_id))
        conn.execute(delete(objets).where(objets.c.id_objet == obj_id))
    return True

def delete_mot_cle(keyword: str, mot_cle: str) -> bool:
    """
    Delete one keyword from an object. Returns True if deleted, False otherwise.
    """
    obj = get_objet_row(keyword)
    if not obj:
        return False
    obj_id = obj.id_objet
    with engine.begin() as conn:
        res = conn.execute(
            delete(mots_cles)
            .where(
                mots_cles.c.mot_cle == mot_cle,
                mots_cles.c.id_objet == obj_id
            )
        )
    return res.rowcount > 0

def delete_in_ref(keyword: str, in_ref: str) -> bool:
    obj = get_objet_row(keyword)
    if not obj:
        return False
    obj_id = obj.id_objet
    with engine.begin() as conn:
        res = conn.execute(
            delete(in_refs)
            .where(
                in_refs.c.in_ref == in_ref,
                in_refs.c.id_objet == obj_id
            )
        )
    return res.rowcount > 0

def delete_pt_ref(keyword: str, pt_ref: str) -> bool:
    obj = get_objet_row(keyword)
    if not obj:
        return False
    obj_id = obj.id_objet
    with engine.begin() as conn:
        res = conn.execute(
            delete(pt_refs)
            .where(
                pt_refs.c.pt_ref == pt_ref,
                pt_refs.c.id_objet == obj_id
            )
        )
    return res.rowcount > 0

def delete_principe_ref(keyword: str, principe_ref: str) -> bool:
    obj = get_objet_row(keyword)
    if not obj:
        return False
    obj_id = obj.id_objet
    with engine.begin() as conn:
        res = conn.execute(
            delete(principes)
            .where(
                principes.c.principe_ref == principe_ref,
                principes.c.id_objet == obj_id
            )
        )
    return res.rowcount > 0

def list_objets_with_keywords():
    with engine.connect() as conn:
        stmt = select(
            objets.c.id_objet,
            objets.c.objet,
            objets.c.definition
        )
        rows = conn.execute(stmt).all()
        result = []
        for row in rows:
            mots = conn.execute(
                select(mots_cles.c.mot_cle).where(mots_cles.c.id_objet == row.id_objet)
            ).scalars().all()
            result.append({
                "id_objet": row.id_objet,
                "objet": row.objet,
                "definition": row.definition,
                "mots_cles": mots
            })
        return result