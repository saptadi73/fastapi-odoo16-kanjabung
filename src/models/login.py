from pydantic import BaseModel, Field
from typing import Any, Optional

class LoginRequest(BaseModel):
    username: str = Field(..., description="Username untuk login")
    password: str = Field(..., description="Password untuk login")

    class Config:
        json_schema_extra = {
            "example": {
                "username": "admin",
                "password": "admin",
            }
        }
class LoginResponse(BaseModel):
    status: str
    description: str
    access_token: Optional[Any] = None