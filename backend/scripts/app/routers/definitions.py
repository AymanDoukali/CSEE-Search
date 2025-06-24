# defintions router for handling definitions and related operations
# This module provides endpoints to create, read, update, patch, and delete definitions.

from fastapi import APIRouter, HTTPException, status
from typing import List
from app import crud, schemas

router = APIRouter()


# --- GET routes ---
@router.get("/define/{keyword}", response_model=schemas.DefinitionResponse)
def define(keyword: str):
    obj = crud.get_objet_row(keyword)
    if obj:
        return schemas.DefinitionResponse(objet=obj.objet, definition=obj.definition)
    obj_id = crud.get_objet_id_by_mot(keyword)
    if obj_id:
        details = crud.get_details(keyword)
        return schemas.DefinitionResponse(
            objet=details["objet"],
            definition=details["definition"],
            mot_cle=keyword
        )
    raise HTTPException(404, f"Keyword '{keyword}' not found")

@router.get("/definitions", response_model=List[schemas.DefinitionResponse])
def list_defs():
    entries = crud.list_definitions()
    return [schemas.DefinitionResponse(**e) for e in entries]

@router.get("/details/{keyword}", response_model=schemas.DetailedDefinition)
def details(keyword: str):
    details = crud.get_details(keyword)
    if not details:
        raise HTTPException(404, f"Keyword '{keyword}' not found")
    return schemas.DetailedDefinition(**details)


# --- POST routes ---
@router.post("/definitions", response_model=schemas.DetailedDefinition,
             status_code=status.HTTP_201_CREATED)
def create(defn: schemas.DefinitionCreate):
    result = crud.create_definition(defn)
    return schemas.DetailedDefinition(**result)


# --- PATCH routes ---
@router.patch(
    "/definitions/{keyword}",
    response_model=schemas.DetailedDefinition,
    summary="Partially update a definition (including its text)"
)
def patch(keyword: str, patch: schemas.DefinitionPatch):
    result = crud.patch_definition(keyword, patch)
    if not result:
        raise HTTPException(404, f"Keyword '{keyword}' not found")
    return schemas.DetailedDefinition(**result)


# --- PUT routes ---
@router.put(
    "/definitions/{keyword}",
    response_model=schemas.DetailedDefinition,
    summary="Fully replace a definition (including the text)"
)
def update(keyword: str, upd: schemas.DefinitionUpdate):
    result = crud.update_definition(keyword, upd)
    if not result:
        raise HTTPException(404, f"Keyword '{keyword}' not found")
    return schemas.DetailedDefinition(**result)


# --- DELETE routes ---
@router.delete("/definitions/{keyword}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_def(keyword: str):
    success = crud.delete_definition(keyword)
    if not success:
        raise HTTPException(404, f"Keyword '{keyword}' not found")

@router.delete(
    "/definitions/{keyword}/keywords/{mot_cle}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single keyword from an object"
)
def delete_keyword(keyword: str, mot_cle: str):
    if not crud.delete_mot_cle(keyword, mot_cle):
        # differentiate between object-not-found vs keyword-not-found if you like
        raise HTTPException(
            status_code=404,
            detail=f"mot-clé '{mot_cle}' not found for object '{keyword}'"
        )

@router.delete(
    "/definitions/{keyword}/in/{in_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single IN reference from an object"
)
def delete_in_ref(keyword: str, in_ref: str):
    if not crud.delete_in_ref(keyword, in_ref):
        raise HTTPException(
            status_code=404,
            detail=f"IN reference '{in_ref}' not found for object '{keyword}'"
        )

@router.delete(
    "/definitions/{keyword}/pt/{pt_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single PT reference from an object"
)
def delete_pt_ref(keyword: str, pt_ref: str):
    if not crud.delete_pt_ref(keyword, pt_ref):
        raise HTTPException(
            status_code=404,
            detail=f"PT reference '{pt_ref}' not found for object '{keyword}'"
        )

@router.delete(
    "/definitions/{keyword}/principes/{principe_ref}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a single principe reference from an object"
)
def delete_principe_ref(keyword: str, principe_ref: str):
    if not crud.delete_principe_ref(keyword, principe_ref):
        raise HTTPException(
            status_code=404,
            detail=f"Principe reference '{principe_ref}' not found for object '{keyword}'"
        )