"""
SQLAlchemy Base Configuration

This module provides the declarative base class for all ORM models.
All models should inherit from this Base class to ensure proper
table creation and relationship management.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.
    
    Using SQLAlchemy 2.x style with DeclarativeBase for:
    - Type hint support
    - Better IDE integration
    - Modern Python dataclass-like syntax
    """
    pass
