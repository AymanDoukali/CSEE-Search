# defintions router for handling definitions and related operations
# This module provides endpoints to create, read, update, patch, and delete definitions.
import csv
import sys
sys.path.append("../../../utils")

from utils.utils import parse_csv
from app.db.schemas import definitions as schemas
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from app.crud import definitions
from app.api.auth.auth_dependencies import get_current_user, require_roles
from fastapi import UploadFile, File
import os
from dotenv import load_dotenv


load_dotenv()

router = APIRouter(prefix="/api/definitions",
                   tags=["Definitions"],
    dependencies=[Depends(get_current_user)])


# --- GET routes ---
@router.get("/{keyword}", response_model=schemas.DefinitionResponse)
def define(keyword: str):
    obj = definitions.get_objet_row(keyword)
    if obj:
        return schemas.DefinitionResponse(objet=obj.objet, definition=obj.definition)
    obj_id = definitions.get_objet_id_by_mot(keyword)
    if obj_id:
        details = definitions.get_details(keyword)
        return schemas.DefinitionResponse(
            objet=details["objet"],
            definition=details["definition"],
            mot_cle=keyword
        )
    raise HTTPException(404, f"Keyword '{keyword}' not found")

@router.get("", response_model=List[schemas.DefinitionResponse])
def list_defs():
    #entries = definitions.list_definitions()
    #return [schemas.DefinitionResponse(**e) for e in entries]
    results = definitions.list_objets_with_keywords()
    return [schemas.DefinitionResponse(**e) for e in results]

@router.get("/{keyword}/details", response_model=schemas.DetailedDefinition)
def details(keyword: str):
    details = definitions.get_details(keyword)
    if not details:
        raise HTTPException(404, f"Keyword '{keyword}' not found")
    return schemas.DetailedDefinition(**details)


# --- POST routes ---
@router.post("", response_model=schemas.DetailedDefinition,
             status_code=status.HTTP_201_CREATED)
def create(defn: schemas.DefinitionCreate,
           current_user=Depends(require_roles(["contributeur", "admin"]))):
    result = definitions.create_definition(defn)
    return schemas.DetailedDefinition(**result)


# --- PATCH routes ---
@router.patch(
    "/{keyword}",
    response_model=schemas.DetailedDefinition,
    summary="Partially update a definition (including its text)"
)
def patch(keyword: str, patch: schemas.DefinitionPatch,
          current_user=Depends(require_roles(["contributeur", "admin"]))):
    result = definitions.patch_definition(keyword, patch)
    if not result:
        raise HTTPException(404, f"Keyword '{keyword}' not found")
    return schemas.DetailedDefinition(**result)


# --- PUT routes ---
@router.put(
    "/{keyword}",
    response_model=schemas.DetailedDefinition,
    summary="Fully replace a definition (including the text)"
)
def update(keyword: str, upd: schemas.DefinitionUpdate,
           current_user=Depends(require_roles(["contributeur", "admin"]))):
    result = definitions.update_definition(keyword, upd)
    if not result:
        raise HTTPException(404, f"Keyword '{keyword}' not found")
    return schemas.DetailedDefinition(**result)


# --- DELETE routes ---
@router.delete("/{keyword}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_def(keyword: str,
               current_user=Depends(require_roles(["contributeur", "admin"]))):
    success = definitions.delete_definition(keyword)
    if not success:
        raise HTTPException(404, f"Keyword '{keyword}' not found")

@router.delete(
    "/{keyword}/mot-cle/{mot_cle}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single keyword from an object"
)
def delete_keyword(keyword: str, 
                   mot_cle: str,
                   current_user=Depends(require_roles(["contributeur", "admin"]))):
    if not definitions.delete_mot_cle(keyword, mot_cle):
        # differentiate between object-not-found vs keyword-not-found if you like
        raise HTTPException(
            status_code=404,
            detail=f"mot-clé '{mot_cle}' not found for object '{keyword}'"
        )

@router.delete(
    "/{keyword}/in-ref/{in_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single IN reference from an object"
)
def delete_in_ref(keyword: str, 
                  in_ref: str,
                  current_user=Depends(require_roles(["contributeur", "admin"]))):
    if not definitions.delete_in_ref(keyword, in_ref):
        raise HTTPException(
            status_code=404,
            detail=f"IN reference '{in_ref}' not found for object '{keyword}'"
        )

@router.delete(
    "/{keyword}/pt-ref/{pt_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single PT reference from an object"
)
def delete_pt_ref(keyword: str, 
                  pt_ref: str,
                  current_user=Depends(require_roles(["contributeur", "admin"]))):
    if not definitions.delete_pt_ref(keyword, pt_ref):
        raise HTTPException(
            status_code=404,
            detail=f"PT reference '{pt_ref}' not found for object '{keyword}'"
        )

@router.delete(
    "/{keyword}/pr-ref/{principe_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single principe reference from an object"
)
def delete_principe_ref(keyword: str, 
                        principe_ref: str,
                        current_user=Depends(require_roles(["contributeur", "admin"]))):
    if not definitions.delete_principe_ref(keyword, principe_ref):
        raise HTTPException(
            status_code=404,
            detail=f"Principe reference '{principe_ref}' not found for object '{keyword}'"
        )
    

@router.post(
    "/upload-csv",
    response_model=List[schemas.DetailedDefinition],
    summary="Upload a CSV file with definitions and create folders for each objet"
)
async def upload_definitions_csv(
    file: UploadFile = File(...),
    current_user=Depends(require_roles(["contributeur", "admin"]))
):
    # Extension check
    filename = file.filename
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed."
        )

    items = []
    content = await file.read()
    content = content.decode("utf-8")
    reader = csv.DictReader(content.splitlines())
    for row in reader:
        # 1) Core fields
        objet      = row.get('objet', '').strip()
        definition = row.get('definition', '').strip()

        # 2) List fields: split on whitespace
        mots_cles = row.get('mots_cles', '').strip()
        in_refs   = row.get('in', '').strip()
        pt_refs   = row.get('pt', '').strip()
        principes = row.get('principes', '').strip()

        payload = {
            "objet":      objet,
            "definition": definition,
            "dossier":    True,
            "mots_cles":  mots_cles.split()   if mots_cles  else [],
            "in_refs":    in_refs.split()     if in_refs    else [],
            "pt_refs":    pt_refs.split()     if pt_refs    else [],
            "principes":  principes.split()   if principes  else []
        }

        # Add to DB
        try:
            db_result = definitions.create_definition(schemas.DefinitionCreate(**payload))
            items.append(schemas.DetailedDefinition(**db_result))
        except Exception as e:
            print(f"Error processing row {row}: {e}")
            continue

    return items