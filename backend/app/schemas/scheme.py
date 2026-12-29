from typing import Optional
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class SchemeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    scheme_id: str
    scheme_code: Optional[str] = None
    scheme_name: str
    description: Optional[str] = None

    department_id: Optional[str] = None

    government_level: Optional[str] = None
    state: Optional[str] = None
    scheme_category: Optional[str] = None
    benefit_type: Optional[str] = None
    benefit_amount: Optional[Decimal] = None
    benefit_frequency: Optional[str] = None

    application_url: Optional[str] = None
    application_start_date: Optional[date] = None
    application_end_date: Optional[date] = None

    scheme_status: str
    created_at: datetime
    updated_at: datetime


class SchemeListResponse(BaseModel):
    total: int
    page: int
    limit: int
    schemes: list[SchemeResponse]