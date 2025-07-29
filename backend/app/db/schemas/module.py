# app/db/schemas/module.py

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class ModuleBase(BaseModel):
    title: str = Field(..., example="Intro to Networking")
    description: Optional[str] = Field(None, example="Basics of TCP/IP")
    is_restricted: bool = Field(False, description="If true, only assigned métiers can access")
    folder_name: str = Field(..., example="intro_to_networking")

class ModuleCreate(ModuleBase):
    """Schema for creating a module (all fields required except description)."""
    pass

class ModuleUpdate(BaseModel):
    """Schema for updating a module (all fields optional)."""
    title: Optional[str] = None
    description: Optional[str] = None
    is_restricted: Optional[bool] = None
    folder_name: Optional[str] = None

class ModuleRead(ModuleBase):
    """Schema returned on reads, includes timestamps and ID."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True




# app/db/schemas/module.py
from pydantic import BaseModel, Field

class PrerequisiteCreate(BaseModel):
    """
    Schema for adding a prerequisite to a module.
    """
    required_module_id: int = Field(
        ...,
        example=2,
        description="ID of the module that must be completed first"
    )

from pydantic import BaseModel, Field
from typing import List

class ModuleMetierAssign(BaseModel):
    """
    Request schema to assign a métier to a module.
    """
    metier_id: int = Field(
        ...,
        description="ID of the métier to assign to the module",
        example=3
    )

class MetierRead(BaseModel):
    """
    Response schema for métier objects.
    """
    id: int
    name: str

    class Config:
        from_attributes = True

class ModuleSummary(BaseModel):
    """
    Summary schema for modules, used in lists.
    """
    id: int
    title: str
    description: Optional[str] = None

class ModuleDetails(ModuleRead):
    """Detailed view of a module, including prerequisites and métiers."""
    id: int
    title: str
    description: Optional[str]
    is_restricted: bool
    folder_name: str
    created_at: datetime
    updated_at: datetime
    prerequisites: list[ModuleSummary] = []
    metiers: list[MetierRead] = []

