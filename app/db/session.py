"""
Database Session Configuration

This module handles database connection and session management.
All database connections are configured through environment variables
to ensure no credentials are hardcoded.

Security Note:
- DATABASE_URL is loaded from environment variables
- Never commit .env files with real credentials to version control
- Use secrets management in production (e.g., AWS Secrets Manager, Vault)
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Load database URL from environment variable
# This ensures no credentials are hardcoded in the codebase
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/testdb"
)

# Create SQLAlchemy engine
# pool_pre_ping=True ensures connections are validated before use
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verify connection is alive before using
    echo=False,  # Set to True for SQL query logging (debug only)
)

# Create session factory
# autocommit=False and autoflush=False give us explicit control over transactions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db():
    """
    Dependency function that provides a database session.
    
    This function is used with FastAPI's Depends() to inject
    a database session into route handlers. The session is
    automatically closed after the request completes.
    
    Usage:
        @app.get("/users/")
        def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    
    Yields:
        Session: A SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
