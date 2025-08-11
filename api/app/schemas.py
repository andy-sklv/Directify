from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

class UserOut(BaseModel):
    id: int
    email: EmailStr
    plan: str
    subscription_status: str
    trial_ends_at: datetime | None
    class Config:
        from_attributes = True

class RegisterIn(BaseModel):
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class FileOut(BaseModel):
    id: int
    filename: str
    size_bytes: int
    mime_type: str
    is_test: bool
    expires_at: datetime | None
    short_url: str | None = None
    direct_url: str | None = None

class DomainOut(BaseModel):
    host: str
    verified: bool
    verify_token: str

class CreateShortIn(BaseModel):
    file_id: int
    domain: str | None = None

class SubscriptionCreateIn(BaseModel):
    period: str = Field(pattern="^(month|year)$")
    tier: str = Field(pattern="^(lite|pro)$")
