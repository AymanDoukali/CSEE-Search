from typing import List, Optional
from pydantic import BaseModel


### Definition schemas
class DefinitionResponse(BaseModel):
    objet: str
    definition: str
    mots_cles: Optional[List[str]] = []

class DetailedDefinition(BaseModel):
    objet: str
    definition: str
    dossier: bool
    mots_cles: List[str]
    in_refs: List[str]
    pt_refs: List[str]
    principes: List[str]
    

class DefinitionCreate(BaseModel):
    objet: str
    definition: str
    dossier: bool = False
    mots_cles: List[str] = []
    in_refs: List[str] = []
    pt_refs: List[str] = []
    principes: List[str] = []

class DefinitionUpdate(BaseModel):
    definition: str
    dossier: bool
    mots_cles: List[str] = []
    in_refs: List[str] = []
    pt_refs: List[str] = []
    principes: List[str] = []

class DefinitionPatch(BaseModel):
    definition: Optional[str] = None
    dossier: Optional[bool]  = None
    mots_cles: Optional[List[str]] = None
    in_refs: Optional[List[str]]   = None
    pt_refs: Optional[List[str]]   = None
    principes: Optional[List[str]] = None

