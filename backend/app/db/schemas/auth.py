from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserOut(BaseModel):
    id: int
    first: str
    last: str
    email: EmailStr
    role: str
    metier: Optional[str]

class TokenWithUser(BaseModel):
    access_token: str
    user: UserOut


