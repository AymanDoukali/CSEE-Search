from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime

class UserProgressBase(BaseModel):
    status: Literal["started", "submitted", "validated"] = Field(
        ..., description="Current progress status"
    )

class UserProgressRead(UserProgressBase):
    """
    Response schema for user progress on a module.
    """
    id: int
    user_id: int
    module_id: int
    submitted_at: Optional[datetime]
    validated_by: Optional[int]
    date_of_validation: Optional[datetime]
    started_at: Optional[datetime]

    class Config:
        from_attributes = True

class UserProgressUpdate(BaseModel):
    """
    Schema for admins to update a user’s progress status.
    """
    status: Literal["started", "submitted", "validated"]

class UserProgressWithModuleName(BaseModel):
    first: str
    last: str
    user_id: int
    module_id: int
    module_name: str
    status: str
    validator_first: Optional[str] = None
    validator_last: Optional[str] = None
    date_of_validation: Optional[datetime] = None
