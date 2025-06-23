import os
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import (
    create_engine, MetaData, Table,
    Column, Integer, Text, Boolean, select, insert, update, delete
)

# 1. Load environment variables
load_dotenv()  # looks for a .env file in project root
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://intern_user:intern_pwd@localhost/csee_db")
IMAGE_ROOT = os.getenv("IMAGE_ROOT", "../src/Images")




# 2. SQLAlchemy engine & metadata
engine = create_engine(DATABASE_URL, echo=True)
metadata = MetaData()

# 3. Table definitions
objets = Table(
    "objets", metadata,
    Column("id_objet", Integer, primary_key=True, autoincrement=True),
    Column("objet",    Text,   nullable=False, unique=True),
    Column("definition", Text, nullable=False),
    Column("dossier",  Boolean, nullable=False, default=False),
)

mots_cles = Table(
    "mots_cles", metadata,
    Column("id_mot_cle", Integer, primary_key=True, autoincrement=True),
    Column("mot_cle",    Text,    nullable=False, unique=True),
    Column("id_objet",   Integer, nullable=False),
    # foreign key
    Column("obj_fk",     Integer, nullable=False),
)

in_refs = Table(
    "in_refs", metadata,
    Column("id_in_ref", Integer, primary_key=True, autoincrement=True),
    Column("in_ref",    Text,    nullable=False),
    Column("id_objet",  Integer, nullable=False),
)

pt_refs = Table(
    "pt_refs", metadata,
    Column("id_pt_ref", Integer, primary_key=True, autoincrement=True),
    Column("pt_ref",    Text,    nullable=False),
    Column("id_objet",  Integer, nullable=False),
)

principes = Table(
    "principes", metadata,
    Column("id_principe_ref", Integer, primary_key=True, autoincrement=True),
    Column("principe_ref",    Text,    nullable=False),
    Column("id_objet",        Integer, nullable=False),
)

# 4. Create tables if they don’t exist yet
metadata.create_all(engine)

# 5. FastAPI app & response model
app = FastAPI(title="CSEE Search API")


app.mount(
    "/images",
    StaticFiles(directory=IMAGE_ROOT),
    name="images"
    )


class DefinitionResponse(BaseModel):
    objet: str
    definition: str
    mot_cle: Optional[str] = None

# 6. Route: lookup a keyword and return its definition
@app.get("/define/{keyword}", response_model=DefinitionResponse)
def get_definition(keyword: str):
    with engine.connect() as conn:
        # 1) Direct lookup in objets
        stmt_obj = select(objets.c.objet, objets.c.definition) \
                   .where(objets.c.objet == keyword)
        obj_row = conn.execute(stmt_obj).first()
        if obj_row:
            return DefinitionResponse(
                objet=obj_row.objet,
                definition=obj_row.definition
            )

        # 2) Fallback: lookup in mots_cles → id_objet → definition
        stmt_key = select(mots_cles.c.id_objet) \
                   .where(mots_cles.c.mot_cle == keyword)
        key_row = conn.execute(stmt_key).first()
        if key_row:
            stmt_linked = select(objets.c.objet, objets.c.definition) \
                          .where(objets.c.id_objet == key_row.id_objet)
            linked = conn.execute(stmt_linked).first()
            if linked:
                return DefinitionResponse(
                    objet=linked.objet,
                    definition=linked.definition,
                    mot_cle=keyword
                )

        # 3) Not found in either table
        raise HTTPException(
            status_code=404,
            detail=f"Keyword '{keyword}' not found"
        )



# 7. Route: list all definitions
@app.get("/definitions", response_model=List[DefinitionResponse])
def list_definitions():
    stmt = select(objets.c.objet, objets.c.definition)
    with engine.connect() as conn:
        rows = conn.execute(stmt).all()
    return [ DefinitionResponse(objet=r.objet, definition=r.definition) for r in rows ]


# --- 8. Detailed response model ---
class DetailedDefinition(BaseModel):
    objet: str
    definition: str
    dossier: bool
    mots_cles: List[str]
    in_refs:    List[str]
    pt_refs:    List[str]
    principes:  List[str]

# --- 9. Route: get full details for one keyword ---
@app.get("/details/{keyword}", response_model=DetailedDefinition)
def get_details(keyword: str):
    with engine.connect() as conn:
        # 1) fetch the main object row
        stmt_obj = (
            select(
                objets.c.id_objet,
                objets.c.objet,
                objets.c.definition,
                objets.c.dossier
            )
            .where(objets.c.objet == keyword)
        )
        obj_row = conn.execute(stmt_obj).first()
        if not obj_row:
            raise HTTPException(status_code=404, detail=f"Keyword '{keyword}' not found")

        obj_id = obj_row.id_objet

        # 2) fetch all IN references
        in_rows = conn.execute(
            select(in_refs.c.in_ref)
            .where(in_refs.c.id_objet == obj_id)
        ).scalars().all()

        # 3) fetch all PT references
        pt_rows = conn.execute(
            select(pt_refs.c.pt_ref)
            .where(pt_refs.c.id_objet == obj_id)
        ).scalars().all()

        # 4) fetch all Principes
        principes_rows = conn.execute(
            select(principes.c.principe_ref)
            .where(principes.c.id_objet == obj_id)
        ).scalars().all()

        # 5) fetch all keywords
        mots_cles_rows = conn.execute(
            select(mots_cles.c.mot_cle)
            .where(mots_cles.c.id_objet == obj_id)
        ).scalars().all()

    return DetailedDefinition(
        objet      = obj_row.objet,
        definition = obj_row.definition,
        dossier    = obj_row.dossier,
        in_refs    = in_rows,
        pt_refs    = pt_rows,
        principes  = principes_rows,
        mots_cles  = mots_cles_rows
    )


class DefinitionCreate(BaseModel):
    objet: str
    definition: str
    dossier: bool = False
    in_refs: List[str] = []
    pt_refs: List[str] = []
    principes: List[str] = []

class DefinitionUpdate(BaseModel):
    definition: str
    dossier: bool
    in_refs: List[str] = []
    pt_refs: List[str] = []
    principes: List[str] = []


# 10. Create a new object + all its refs
@app.post("/definitions", response_model=DetailedDefinition, status_code=status.HTTP_201_CREATED)
def create_definition(defn: DefinitionCreate):
    with engine.begin() as conn:
        # insert into objets
        res = conn.execute(
            insert(objets).values(
                objet=defn.objet,
                definition=defn.definition,
                dossier=defn.dossier
            )
        )
        obj_id = res.inserted_primary_key[0]

        # bulk‐insert refs
        if defn.in_refs:
            conn.execute(
                insert(in_refs),
                [ {"in_ref": code, "id_objet": obj_id} for code in defn.in_refs ]
            )
        if defn.pt_refs:
            conn.execute(
                insert(pt_refs),
                [ {"pt_ref": code, "id_objet": obj_id} for code in defn.pt_refs ]
            )
        if defn.principes:
            conn.execute(
                insert(principes),
                [ {"principe_ref": code, "id_objet": obj_id} for code in defn.principes ]
            )

    # return the full detail payload
    return get_details(defn.objet)


# 11. Update an existing object + its refs
@app.put("/definitions/{keyword}", response_model=DetailedDefinition)
def update_definition(keyword: str, upd: DefinitionUpdate):
    with engine.begin() as conn:
        # update objets row
        result = conn.execute(
            update(objets)
            .where(objets.c.objet == keyword)
            .values(definition=upd.definition, dossier=upd.dossier)
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail=f"Keyword '{keyword}' not found")

        # fetch the id_objet
        obj_id = conn.execute(
            select(objets.c.id_objet).where(objets.c.objet == keyword)
        ).scalar_one()

        # clear existing refs
        conn.execute(delete(in_refs).where(in_refs.c.id_objet == obj_id))
        conn.execute(delete(pt_refs).where(pt_refs.c.id_objet == obj_id))
        conn.execute(delete(principes).where(principes.c.id_objet == obj_id))

        # re-insert new refs
        if upd.in_refs:
            conn.execute(
                insert(in_refs),
                [ {"in_ref": code, "id_objet": obj_id} for code in upd.in_refs ]
            )
        if upd.pt_refs:
            conn.execute(
                insert(pt_refs),
                [ {"pt_ref": code, "id_objet": obj_id} for code in upd.pt_refs ]
            )
        if upd.principes:
            conn.execute(
                insert(principes),
                [ {"principe_ref": code, "id_objet": obj_id} for code in upd.principes ]
            )

    return get_details(keyword)


# DELETE /definitions/{keyword}

@app.delete(
    "/definitions/{keyword}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an object and all its references"
)
def delete_definition(keyword: str):
    with engine.begin() as conn:
        # 1) Look up the object’s ID
        obj_row = conn.execute(
            select(objets.c.id_objet)
            .where(objets.c.objet == keyword)
        ).first()
        if not obj_row:
            raise HTTPException(404, f"Keyword '{keyword}' not found")

        obj_id = obj_row.id_objet

        # 2) Delete ALL child records for that object
        conn.execute(delete(mots_cles).where(mots_cles.c.id_objet == obj_id))
        conn.execute(delete(in_refs)  .where(in_refs.c.id_objet   == obj_id))
        conn.execute(delete(pt_refs)  .where(pt_refs.c.id_objet   == obj_id))
        conn.execute(delete(principes).where(principes.c.id_objet == obj_id))

        # 3) Delete the object itself
        conn.execute(delete(objets).where(objets.c.id_objet == obj_id))

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# DELETE /definitions/{keyword}/keywords/{mot_cle}
@app.delete(
    "/definitions/{keyword}/keywords/{mot_cle}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single keyword from an object"
)
def delete_keyword(keyword: str, mot_cle: str):
    with engine.begin() as conn:
        # ensure object exists
        obj = conn.execute(
            select(objets.c.id_objet)
            .where(objets.c.objet == keyword)
        ).first()
        if not obj:
            raise HTTPException(404, f"Keyword '{keyword}' not found")

        result = conn.execute(
            delete(mots_cles)
            .where(
                mots_cles.c.mot_cle == mot_cle,
                mots_cles.c.id_objet == obj.id_objet
            )
        )
        if result.rowcount == 0:
            raise HTTPException(
                404,
                f"mot-clé '{mot_cle}' not found for object '{keyword}'"
            )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# DELETE /definitions/{keyword}/in/{in_ref}
@app.delete(
    "/definitions/{keyword}/in/{in_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single IN reference from an object"
)
def delete_in_ref(keyword: str, in_ref: str):
    with engine.begin() as conn:
        obj = conn.execute(
            select(objets.c.id_objet)
            .where(objets.c.objet == keyword)
        ).first()
        if not obj:
            raise HTTPException(404, f"Keyword '{keyword}' not found")

        result = conn.execute(
            delete(in_refs)
            .where(
                in_refs.c.in_ref == in_ref,
                in_refs.c.id_objet == obj.id_objet
            )
        )
        if result.rowcount == 0:
            raise HTTPException(
                404,
                f"IN reference '{in_ref}' not found for object '{keyword}'"
            )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# DELETE /definitions/{keyword}/pt/{pt_ref}
@app.delete(
    "/definitions/{keyword}/pt/{pt_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single PT reference from an object"
)
def delete_pt_ref(keyword: str, pt_ref: str):
    with engine.begin() as conn:
        obj = conn.execute(
            select(objets.c.id_objet)
            .where(objets.c.objet == keyword)
        ).first()
        if not obj:
            raise HTTPException(404, f"Keyword '{keyword}' not found")

        result = conn.execute(
            delete(pt_refs)
            .where(
                pt_refs.c.pt_ref == pt_ref,
                pt_refs.c.id_objet == obj.id_objet
            )
        )
        if result.rowcount == 0:
            raise HTTPException(
                404,
                f"PT reference '{pt_ref}' not found for object '{keyword}'"
            )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# DELETE /definitions/{keyword}/principes/{principe_ref}
@app.delete(
    "/definitions/{keyword}/principes/{principe_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single ‘principe’ reference from an object"
)
def delete_principe_ref(keyword: str, principe_ref: str):
    with engine.begin() as conn:
        obj = conn.execute(
            select(objets.c.id_objet)
            .where(objets.c.objet == keyword)
        ).first()
        if not obj:
            raise HTTPException(404, f"Keyword '{keyword}' not found")

        result = conn.execute(
            delete(principes)
            .where(
                principes.c.principe_ref == principe_ref,
                principes.c.id_objet == obj.id_objet
            )
        )
        if result.rowcount == 0:
            raise HTTPException(
                404,
                f"Principe reference '{principe_ref}' not found for object '{keyword}'"
            )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# 1) New Pydantic model for PATCH
class DefinitionPatch(BaseModel):
    definition: Optional[str] = None
    dossier:    Optional[bool]  = None
    in_refs:    Optional[List[str]] = None
    pt_refs:    Optional[List[str]] = None
    principes:  Optional[List[str]] = None

# 2) PATCH endpoint
@app.patch(
    "/definitions/{keyword}",
    response_model=DetailedDefinition,
    summary="Partially update a definition and/or its references"
)
def patch_definition(keyword: str, patch: DefinitionPatch):
    with engine.begin() as conn:
        # a) Fetch the object ID
        obj_row = conn.execute(
            select(objets.c.id_objet)
            .where(objets.c.objet == keyword)
        ).first()
        if not obj_row:
            raise HTTPException(404, f"Keyword '{keyword}' not found")
        obj_id = obj_row.id_objet

        # b) Update the objets table if needed
        to_update = {}
        if patch.definition    is not None: to_update["definition"] = patch.definition
        if patch.dossier       is not None: to_update["dossier"]    = patch.dossier
        if to_update:
            conn.execute(
                update(objets)
                .where(objets.c.id_objet == obj_id)
                .values(**to_update)
            )

        # c) Replace IN refs if provided
        if patch.in_refs is not None:
            conn.execute(delete(in_refs).where(in_refs.c.id_objet == obj_id))
            if patch.in_refs:
                conn.execute(
                    insert(in_refs),
                    [{"in_ref": code, "id_objet": obj_id} for code in patch.in_refs]
                )

        # d) Replace PT refs if provided
        if patch.pt_refs is not None:
            conn.execute(delete(pt_refs).where(pt_refs.c.id_objet == obj_id))
            if patch.pt_refs:
                conn.execute(
                    insert(pt_refs),
                    [{"pt_ref": code, "id_objet": obj_id} for code in patch.pt_refs]
                )

        # e) Replace principes if provided
        if patch.principes is not None:
            conn.execute(delete(principes).where(principes.c.id_objet == obj_id))
            if patch.principes:
                conn.execute(
                    insert(principes),
                    [{"principe_ref": code, "id_objet": obj_id} for code in patch.principes]
                )

    # f) Return the fresh view
    return get_details(keyword)


@app.get("/definitions/{keyword}/images", response_model=List[str])
def list_images(keyword: str):
    # check that the object exists and dossier==true
    with engine.connect() as conn:
        row = conn.execute(
            select(objets.c.dossier)
            .where(objets.c.objet == keyword)
        ).first()
        if not row:
            raise HTTPException(404, f"Object '{keyword}' not found")
        if not row.dossier:
            raise HTTPException(404, f"No image folder for '{keyword}'")

    dir_path = os.path.join(IMAGE_ROOT, keyword)
    if not os.path.isdir(dir_path):
        raise HTTPException(404, f"No image folder on disk for '{keyword}'")

    files = [
        f for f in os.listdir(dir_path)
        if os.path.isfile(os.path.join(dir_path, f))
           and f.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))
    ]
    # return the public URLs for each file
    return [f"/images/{keyword}/{fname}" for fname in files]
