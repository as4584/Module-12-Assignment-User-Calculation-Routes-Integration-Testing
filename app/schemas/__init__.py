"""
Pydantic Schemas Package

This package contains Pydantic models for request/response validation.
Schemas ensure data integrity and provide automatic API documentation.
"""

from app.schemas.user import UserCreate, UserRead

__all__ = ["UserCreate", "UserRead"]
