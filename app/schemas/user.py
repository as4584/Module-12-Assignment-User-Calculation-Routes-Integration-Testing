"""
User Pydantic Schemas

This module defines Pydantic v2 schemas for user data validation.
Schemas are separated into input (Create) and output (Read) models
to ensure sensitive data like passwords are never exposed.

Security Design:
- UserCreate accepts raw password (for hashing)
- UserRead NEVER includes password_hash
- Email validation uses Pydantic's EmailStr type
- ORM mode enabled for SQLAlchemy integration
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """
    Schema for creating a new user.
    
    This schema is used for POST requests to create users.
    The password is accepted as plain text here but MUST be
    hashed before storage in the database.
    
    Attributes:
        username: Unique username (3-255 characters)
        email: Valid email address (validated by EmailStr)
        password: Plain text password (write-only, min 8 characters)
    
    Security Note:
        The password field is write-only - it should NEVER be
        logged, returned in responses, or stored without hashing.
    """
    
    username: str = Field(
        ...,
        min_length=3,
        max_length=255,
        description="Unique username for the account",
        examples=["johndoe"],
    )
    
    email: EmailStr = Field(
        ...,
        description="Valid email address for the account",
        examples=["john.doe@example.com"],
    )
    
    # Password is write-only and should never be returned or logged
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Plain text password (will be securely hashed)",
        examples=["SecureP@ssw0rd!"],
    )
    
    model_config = ConfigDict(
        # Pydantic v2 configuration
        str_strip_whitespace=True,  # Strip whitespace from strings
        json_schema_extra={
            "example": {
                "username": "johndoe",
                "email": "john.doe@example.com",
                "password": "SecureP@ssw0rd!",
            }
        },
    )


class UserRead(BaseModel):
    """
    Schema for reading/returning user data.
    
    This schema is used for GET requests and response models.
    It EXPLICITLY EXCLUDES password_hash to prevent accidental
    exposure of sensitive credential data.
    
    Attributes:
        id: User's unique identifier
        username: User's username
        email: User's email address
        created_at: Account creation timestamp
    
    Security Note:
        password_hash is intentionally NOT included in this schema.
        This ensures that even if a developer accidentally tries to
        return a User object, the password hash will not be serialized.
    """
    
    id: int = Field(
        ...,
        description="Unique user identifier",
        examples=[1],
    )
    
    username: str = Field(
        ...,
        description="User's unique username",
        examples=["johndoe"],
    )
    
    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["john.doe@example.com"],
    )
    
    created_at: datetime = Field(
        ...,
        description="Account creation timestamp (UTC)",
        examples=["2024-01-15T10:30:00Z"],
    )
    
    # Note: password_hash is INTENTIONALLY NOT INCLUDED
    # This prevents accidental exposure of password hashes in API responses
    
    model_config = ConfigDict(
        # Enable ORM mode for SQLAlchemy model compatibility
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "username": "johndoe",
                "email": "john.doe@example.com",
                "created_at": "2024-01-15T10:30:00Z",
            }
        },
    )
