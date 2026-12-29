from uuid import UUID
from typing import Optional
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CitizenProfileCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None

    state: Optional[str] = None
    district: Optional[str] = None
    taluka: Optional[str] = None
    village: Optional[str] = None
    pincode: Optional[str] = Field(default=None, max_length=10)

    occupation: Optional[str] = None
    annual_income: Optional[Decimal] = Field(default=None, ge=0)
    social_category: Optional[str] = None
    is_farmer: bool = False


class CitizenProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None

    state: Optional[str] = None
    district: Optional[str] = None
    taluka: Optional[str] = None
    village: Optional[str] = None
    pincode: Optional[str] = Field(default=None, max_length=10)

    occupation: Optional[str] = None
    annual_income: Optional[Decimal] = Field(default=None, ge=0)
    social_category: Optional[str] = None
    is_farmer: Optional[bool] = None


class CitizenProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    profile_id: UUID
    user_id: UUID
    full_name: str
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None

    state: Optional[str] = None
    district: Optional[str] = None
    taluka: Optional[str] = None
    village: Optional[str] = None
    pincode: Optional[str] = None

    occupation: Optional[str] = None
    annual_income: Optional[Decimal] = None
    social_category: Optional[str] = None
    is_farmer: bool