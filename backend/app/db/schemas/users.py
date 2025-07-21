from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from enum import Enum
from datetime import datetime


### User schemas
class UserRoleEnum(str, Enum):
    utilisateur  = "utilisateur"
    contributeur = "contributeur"
    admin        = "admin"

class UserInDB(BaseModel):
    id: int
    first: str
    last: str
    email: EmailStr
    password_hash: str
    role: UserRoleEnum
    created_at: datetime
    metier: Optional[str] = None

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    first: str
    last: str
    email: EmailStr
    password: str = Field(..., min_length=8)
    #role: Optional[UserRoleEnum] = UserRoleEnum.utilisateur

class UserUpdate(BaseModel):
    first: Optional[str]        = None
    last: Optional[str]     = None
    email: Optional[EmailStr] = None
    password: Optional[str]   = Field(None, min_length=8)
    role: Optional[UserRoleEnum] = None
    metier: Optional[str] = None

class UserRead(BaseModel):
    id: int
    first: str
    last: str
    email: EmailStr
    role: UserRoleEnum
    created_at: datetime
    metier: Optional[str] = None

    class Config:
        from_attributes = True

class MetierIn(BaseModel):
    metier: str = Field(..., max_length=100)

class RoleIn(BaseModel):
    role: str = Field(..., pattern="^(utilisateur|contributeur|admin)$")


class PasswordResetRequestIn(BaseModel):
    email: EmailStr

    # Schemas for password reset endpoints
class PasswordResetRequestOut(BaseModel):
    success: bool
    detail: str

class PasswordResetOut(BaseModel):
    success: bool
    detail: str

class PasswordResetIn(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)

class EmailVerifyIn(BaseModel):
    token: str

class EmailVerifyOut(BaseModel):
    success: bool
    detail: str
