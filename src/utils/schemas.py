from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    userid: int
    username: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    hashed_password: str
    plain_password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    hashed_password: Optional[str] = None
    plain_password: Optional[str] = None
    disabled: Optional[bool] = None

class User(BaseModel):
    user_id: int
    username: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    hashed_password: Optional[str] = None
    plain_password: Optional[str] = None
    disabled: bool = False

    class Config:
        from_attributes = True
