
from typing import Optional, Literal

from pydantic import BaseModel, Field, model_validator


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: Optional[str] = Field(default=None, max_length=255)
    mobile_number: Optional[str] = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=128)
    preferred_language: Literal["en", "mr", "hi"] = "mr"

    @model_validator(mode="after")
    def require_contact(self):
        if not self.email and not self.mobile_number:
            raise ValueError("Email or mobile number is required.")
        return self


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    user_id: str
    full_name: Optional[str] = None
    email: Optional[str] = None
    mobile_number: Optional[str] = None
    role: str
    preferred_language: str
    account_status: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
