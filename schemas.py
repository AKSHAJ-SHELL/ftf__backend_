"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class ContactCreate(BaseModel):
    """Schema for creating a new contact."""

    email: EmailStr
    first_name: str
    last_name: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "email": "alice@nonprofit.org",
                "first_name": "Alice",
                "last_name": "Smith",
            }
        }


class ContactResponse(BaseModel):
    """Schema for contact response."""

    id: str
    email: str
    first_name: str
    last_name: Optional[str]
    created_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "alice@nonprofit.org",
                "first_name": "Alice",
                "last_name": "Smith",
                "created_at": "2024-06-03T10:30:45.123Z",
            }
        }


class SendEmailRequest(BaseModel):
    """Schema for sending personalized emails."""

    subject: str
    body_template: str  # Can contain {first_name} placeholder for personalization

    class Config:
        json_schema_extra = {
            "example": {
                "subject": "Hello {first_name}!",
                "body_template": "Hi {first_name},\n\nThank you for being a supporter!\n\nBest regards,\nThe Team",
            }
        }


class EmailSentResponse(BaseModel):
    """Schema for email send response."""

    status: str
    message: str
    recipients_count: int

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "message": "Emails sent successfully",
                "recipients_count": 5,
            }
        }


class ErrorResponse(BaseModel):
    """Schema for error responses."""

    error: str
    detail: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Validation Error",
                "detail": "Email already exists",
            }
        }
