"""
User SQLAlchemy ORM Model

This module defines the User model with proper database constraints
for security and data integrity. All constraints are enforced at the
database level, not just in application code.

Security Considerations:
- Password is stored as a hash, NEVER in plain text
- Unique constraints prevent duplicate accounts
- Indexed fields optimize query performance
- Timezone-aware timestamps ensure consistency across timezones
"""

from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    """
    User model representing registered users in the system.
    
    Attributes:
        id: Primary key, auto-incrementing integer
        username: Unique username, indexed for fast lookups
        email: Unique email address, indexed for fast lookups
        password_hash: Bcrypt hash of the user's password (NEVER plain text)
        created_at: Timezone-aware timestamp of account creation
    
    Database Constraints:
        - username: UNIQUE, NOT NULL, INDEXED
        - email: UNIQUE, NOT NULL, INDEXED
        - password_hash: NOT NULL
    
    Security Notes:
        - The password_hash field stores bcrypt hashed passwords
        - Bcrypt includes salt automatically, preventing rainbow table attacks
        - The hash is computationally expensive, slowing brute force attempts
    """
    
    __tablename__ = "users"
    
    # Primary key with auto-increment
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Unique user identifier",
    )
    
    # Username: unique, indexed, required
    # Using String(255) for reasonable length while maintaining index efficiency
    username: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique username for login",
    )
    
    # Email: unique, indexed, required
    # Email validation is done at the Pydantic schema level
    email: Mapped[str] = mapped_column(
        String(320),  # Max email length per RFC 5321
        unique=True,
        nullable=False,
        index=True,
        comment="Unique email address",
    )
    
    # Password hash: required, never exposed via API
    # Length 60 is standard for bcrypt hashes
    # Using 255 for flexibility with different hash algorithms
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Bcrypt password hash - NEVER store plain text",
    )
    
    # Created at: timezone-aware timestamp
    # Using timezone.utc for consistent, unambiguous timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Account creation timestamp (UTC)",
    )
    
    # Additional indexes for composite queries (optional but good practice)
    __table_args__ = (
        # Composite index example if needed for common queries
        Index("ix_users_username_email", "username", "email"),
        {"comment": "User accounts table with secure password storage"},
    )
    
    def __repr__(self) -> str:
        """String representation for debugging (excludes sensitive data)."""
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"
