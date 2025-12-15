"""
FastAPI Main Application Entry Point

This module configures and runs the FastAPI application with user management endpoints.
It demonstrates secure practices including proper password hashing and database integration.
"""

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db, engine
from app.db.base import Base
from app.db.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.security.password import hash_password

# Create database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Secure User Management API",
    description="A FastAPI application with secure user authentication and PostgreSQL integration",
    version="1.0.0",
)


@app.get("/", tags=["Health"])
def root():
    """Health check endpoint to verify the API is running."""
    return {"status": "healthy", "message": "Welcome to the Secure User Management API"}


@app.post(
    "/users/",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Users"],
)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user with secure password hashing.
    
    - **username**: Unique username for the user
    - **email**: Valid email address (must be unique)
    - **password**: Plain text password (will be securely hashed before storage)
    
    The password is NEVER stored in plain text. It is hashed using bcrypt,
    a slow, salted hashing algorithm designed specifically for passwords.
    """
    # Hash the password before storing - NEVER store plain text passwords
    hashed_password = hash_password(user_data.password)
    
    # Create the user model instance
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
    )
    
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    except IntegrityError as e:
        db.rollback()
        # Check which constraint was violated
        error_message = str(e.orig).lower()
        if "username" in error_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists",
            )
        elif "email" in error_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this username or email already exists",
            )
    
    return db_user


@app.get("/users/{user_id}", response_model=UserRead, tags=["Users"])
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a user by their ID.
    
    Note: The password_hash is NEVER exposed in the response.
    The UserRead schema explicitly excludes sensitive fields.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@app.get("/users/", response_model=list[UserRead], tags=["Users"])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    List all users with pagination support.
    
    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100)
    """
    users = db.query(User).offset(skip).limit(limit).all()
    return users
