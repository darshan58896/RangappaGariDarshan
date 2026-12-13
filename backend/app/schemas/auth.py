"""Authentication and user Pydantic schemas."""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, field_validator


def _normalize_email(value: EmailStr) -> str:
    """Normalize email addresses to lowercase without surrounding whitespace."""
    return str(value).strip().lower()


NormalizedEmail = Annotated[EmailStr, AfterValidator(_normalize_email)]


class RegisterRequest(BaseModel):
    """Payload for registering a new user account."""

    name: str = Field(..., min_length=1, max_length=120)
    email: NormalizedEmail
    password: str = Field(..., min_length=6, max_length=128)

    @field_validator("name")
    @classmethod
    def strip_and_validate_name(cls, value: str) -> str:
        """Trim surrounding whitespace and reject blank names."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Name cannot be blank.")
        return cleaned


class LoginRequest(BaseModel):
    """Payload for authenticating an existing user."""

    email: NormalizedEmail
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    """Public user representation (never exposes password hash)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
    created_at: datetime


class TokenResponse(BaseModel):
    """Authentication response carrying JWT bearer token and user info."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse
