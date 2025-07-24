# defintions router for handling definitions and related operations
# This module provides endpoints to create, read, update, patch, and delete definitions.

from app.db.schemas import definitions as schemas
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from app.crud import definitions
from app.api.auth.auth_dependencies import get_current_user, require_roles

router = APIRouter(prefix="/definitions",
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

@router.get("/", response_model=List[schemas.DefinitionResponse])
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
@router.post("/", response_model=schemas.DetailedDefinition,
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