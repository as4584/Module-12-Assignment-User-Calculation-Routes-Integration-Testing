"""
Unit Tests for Pydantic Schemas

These tests verify that the Pydantic schemas correctly validate input
and properly exclude sensitive data from output.

Test Coverage:
- UserCreate validation (valid and invalid inputs)
- Email format validation
- UserRead excludes password_hash
- ORM mode compatibility
"""

import pytest
from datetime import datetime, timezone
from pydantic import ValidationError

from app.schemas.user import UserCreate, UserRead


class TestUserCreateSchema:
    """Test suite for the UserCreate schema."""
    
    def test_valid_user_create(self):
        """Verify that valid data creates a UserCreate instance."""
        user = UserCreate(
            username="testuser",
            email="test@example.com",
            password="SecurePass123!"
        )
        
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.password == "SecurePass123!"
    
    def test_valid_email_formats(self):
        """Verify that various valid email formats are accepted."""
        valid_emails = [
            "user@example.com",
            "user.name@example.com",
            "user+tag@example.com",
            "user@subdomain.example.com",
            "user123@example.co.uk",
            "user@example.io",
        ]
        
        for email in valid_emails:
            user = UserCreate(
                username="testuser",
                email=email,
                password="SecurePass123!"
            )
            assert user.email == email
    
    def test_invalid_email_rejected(self):
        """
        CRITICAL TEST: Verify that invalid email formats are rejected.
        
        Pydantic's EmailStr type should reject malformed emails.
        """
        invalid_emails = [
            "not_an_email",
            "missing@domain",
            "@nodomain.com",
            "spaces in@email.com",
            "email@",
            "",
            "email@.com",
        ]
        
        for invalid_email in invalid_emails:
            with pytest.raises(ValidationError) as exc_info:
                UserCreate(
                    username="testuser",
                    email=invalid_email,
                    password="SecurePass123!"
                )
            
            # Verify the error is about the email field
            errors = exc_info.value.errors()
            assert any(e["loc"] == ("email",) for e in errors), \
                f"Email '{invalid_email}' should be rejected"
    
    def test_username_min_length(self):
        """Verify that username must be at least 3 characters."""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                username="ab",  # Too short
                email="test@example.com",
                password="SecurePass123!"
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"] == ("username",) for e in errors)
    
    def test_username_max_length(self):
        """Verify that username must not exceed 255 characters."""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                username="a" * 256,  # Too long
                email="test@example.com",
                password="SecurePass123!"
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"] == ("username",) for e in errors)
    
    def test_password_min_length(self):
        """Verify that password must be at least 8 characters."""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                username="testuser",
                email="test@example.com",
                password="short"  # Too short
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"] == ("password",) for e in errors)
    
    def test_password_max_length(self):
        """Verify that password must not exceed 128 characters."""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                username="testuser",
                email="test@example.com",
                password="a" * 129  # Too long
            )
        
        errors = exc_info.value.errors()
        assert any(e["loc"] == ("password",) for e in errors)
    
    def test_missing_required_fields(self):
        """Verify that all fields are required."""
        # Missing username
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com", password="SecurePass123!")
        
        # Missing email
        with pytest.raises(ValidationError):
            UserCreate(username="testuser", password="SecurePass123!")
        
        # Missing password
        with pytest.raises(ValidationError):
            UserCreate(username="testuser", email="test@example.com")
    
    def test_whitespace_stripping(self):
        """Verify that whitespace is stripped from string fields."""
        user = UserCreate(
            username="  testuser  ",
            email="test@example.com",
            password="SecurePass123!"
        )
        
        # Username should have whitespace stripped
        assert user.username == "testuser"


class TestUserReadSchema:
    """Test suite for the UserRead schema."""
    
    def test_valid_user_read(self):
        """Verify that valid data creates a UserRead instance."""
        user = UserRead(
            id=1,
            username="testuser",
            email="test@example.com",
            created_at=datetime.now(timezone.utc)
        )
        
        assert user.id == 1
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.created_at is not None
    
    def test_user_read_excludes_password_hash(self):
        """
        CRITICAL TEST: Verify that UserRead does NOT include password_hash.
        
        This is a security requirement. Even if we try to pass password_hash
        to the schema, it should not be included in the model.
        """
        # Create a UserRead instance
        user = UserRead(
            id=1,
            username="testuser",
            email="test@example.com",
            created_at=datetime.now(timezone.utc)
        )
        
        # Verify password_hash is not an attribute
        assert not hasattr(user, "password_hash") or getattr(user, "password_hash", None) is None
        
        # Verify password_hash is not in the model fields
        field_names = set(user.model_fields.keys())
        assert "password_hash" not in field_names
        
        # Verify password_hash is not in the serialized output
        user_dict = user.model_dump()
        assert "password_hash" not in user_dict
    
    def test_user_read_from_orm_object(self):
        """
        Verify that UserRead can be created from an ORM object.
        
        This tests the from_attributes=True configuration.
        """
        # Create a mock ORM object
        class MockUser:
            id = 1
            username = "testuser"
            email = "test@example.com"
            created_at = datetime.now(timezone.utc)
            password_hash = "$2b$12$hashedpasswordhere"  # This should NOT appear
        
        user = UserRead.model_validate(MockUser())
        
        assert user.id == 1
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        
        # Verify password_hash is NOT included
        assert "password_hash" not in user.model_dump()
    
    def test_user_read_serialization(self):
        """Verify that UserRead serializes correctly to JSON."""
        created_at = datetime(2024, 1, 15, 10, 30, 0, tzinfo=timezone.utc)
        user = UserRead(
            id=1,
            username="testuser",
            email="test@example.com",
            created_at=created_at
        )
        
        json_data = user.model_dump_json()
        
        assert '"id":1' in json_data or '"id": 1' in json_data
        assert '"username":"testuser"' in json_data or '"username": "testuser"' in json_data
        assert '"email":"test@example.com"' in json_data or '"email": "test@example.com"' in json_data
        assert "password" not in json_data.lower()
    
    def test_user_read_does_not_expose_password_in_any_form(self):
        """
        Verify that no password-related data appears in UserRead output.
        
        This is a comprehensive check for password leakage.
        """
        created_at = datetime.now(timezone.utc)
        user = UserRead(
            id=1,
            username="testuser",
            email="test@example.com",
            created_at=created_at
        )
        
        # Check model_dump
        data = user.model_dump()
        assert "password" not in str(data).lower()
        assert "hash" not in str(data).lower()
        
        # Check model_dump_json
        json_data = user.model_dump_json()
        assert "password" not in json_data.lower()
        assert "hash" not in json_data.lower()
        
        # Check __str__ representation
        str_repr = str(user)
        # Note: Pydantic's default repr includes field values, not extra attributes


class TestSchemaCompatibility:
    """Test suite for verifying schema compatibility between Create and Read."""
    
    def test_schemas_have_overlapping_fields(self):
        """Verify that UserCreate and UserRead share common fields."""
        create_fields = set(UserCreate.model_fields.keys())
        read_fields = set(UserRead.model_fields.keys())
        
        # Both should have username and email
        common_fields = create_fields & read_fields
        assert "username" in common_fields
        assert "email" in common_fields
    
    def test_create_has_password_read_does_not(self):
        """Verify the password field difference between schemas."""
        create_fields = set(UserCreate.model_fields.keys())
        read_fields = set(UserRead.model_fields.keys())
        
        # UserCreate should have password
        assert "password" in create_fields
        
        # UserRead should NOT have password or password_hash
        assert "password" not in read_fields
        assert "password_hash" not in read_fields
    
    def test_read_has_id_and_created_at(self):
        """Verify that UserRead has server-generated fields."""
        read_fields = set(UserRead.model_fields.keys())
        
        assert "id" in read_fields
        assert "created_at" in read_fields
