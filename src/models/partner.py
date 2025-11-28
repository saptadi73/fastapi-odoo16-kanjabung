from pydantic import BaseModel, Field, validator
from typing import Optional, Any
from datetime import datetime, time, timedelta, date
from enum import Enum

class associate_type(str, Enum):
    petani = "petani"
    agent = "agent"
    ugreen = "ugreen"
    green = "green"
    koperasi = "koperasi"

class PartnerModel(BaseModel):
    name: str
    # ilo_associate_code: Optional[str]
    street: Optional[str]
    kelurahan: Optional[str]
    kecamatan: Optional[str]
    kabupaten_id: int
    state_id: int
    country_id: int
    family_members: Optional[int]
    education_level_id: int
    ilo_associate: str
    email:str
    employment_contract: Optional[str]
    # associate_type: associate_type

    class Config:
        json_schema_extra = {
            "example": {
                "name": "John Doe",
                "street": "Jl. Kebon Jeruk",
                "kelurahan": "Kebon Jeruk",
                "kecamatan": "Palmerah",
                "kabupaten_id": 123,
                "state_id": 12,
                "country_id": 101,
                "family_members": 4,
                "ilo_associate": "farmers",
                "organization_statue": "member",
                "education_level_id" :1,
                "email": "test@gmail.com"
            }
        }


class PartnerResponse(BaseModel):
    status: str
    description: str
    data: Optional[Any] = None
