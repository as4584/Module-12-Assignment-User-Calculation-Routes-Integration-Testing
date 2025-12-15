"""
Integration Tests for User Database Operations

These tests verify that user operations work correctly with a REAL PostgreSQL database.
They test the complete flow from schema validation through database operations.

Test Coverage:
- User creation in database
- Duplicate username rejection (database constraint)
- Duplicate email rejection (database constraint)
- Password hashing before storage
- Data integrity verification

Requirements:
- Running PostgreSQL database
- DATABASE_URL environment variable set
"""

import pytest
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError

from app.db.models.user import User
from app.schemas.user import UserCreate, UserRead
from app.security.password import hash_password, verify_password


class TestUserCreation:
    """Test suite for creating users in the database."""
    
    def test_create_user_successfully(self, clean_db):
        """Verify that a user can be created in the database."""
        # Prepare user data
        password = "SecurePassword123!"
        password_hash = hash_password(password)
        
        user = User(
            username="testuser",
            email="test@example.com",
            password_hash=password_hash,
        )
        
        clean_db.add(user)
        clean_db.commit()
        clean_db.refresh(user)
        
        # Verify user was created
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.created_at is not None
        
        # Verify password was hashed, not stored in plain text
        assert user.password_hash != password
        assert verify_password(password, user.password_hash)
    
    def test_created_at_is_set_automatically(self, clean_db):
        """Verify that created_at timestamp is set automatically."""
        before = datetime.now(timezone.utc)
        
        user = User(
            username="timestampuser",
            email="timestamp@example.com",
            password_hash=hash_password("password123"),
        )
        
        clean_db.add(user)
        clean_db.commit()
        clean_db.refresh(user)
        
        after = datetime.now(timezone.utc)
        
        # created_at should be between before and after
        assert user.created_at is not None
        
        # Make timezone-aware comparison
        created_at = user.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        
        assert before <= created_at <= after
    
    def test_user_can_be_retrieved_by_id(self, clean_db):
        """Verify that a user can be retrieved by ID."""
        user = User(
            username="retrieveuser",
            email="retrieve@example.com",
            password_hash=hash_password("password123"),
        )
        
        clean_db.add(user)
        clean_db.commit()
        
        # Retrieve the user
        retrieved = clean_db.query(User).filter(User.id == user.id).first()
        
        assert retrieved is not None
        assert retrieved.username == "retrieveuser"
        assert retrieved.email == "retrieve@example.com"
    
    def test_user_can_be_retrieved_by_username(self, clean_db):
        """Verify that a user can be retrieved by username."""
        user = User(
            username="findme",
            email="findme@example.com",
            password_hash=hash_password("password123"),
        )
        
        clean_db.add(user)
        clean_db.commit()
        
        # Retrieve by username
        retrieved = clean_db.query(User).filter(User.username == "findme").first()
        
        assert retrieved is not None
        assert retrieved.id == user.id
    
    def test_user_can_be_retrieved_by_email(self, clean_db):
        """Verify that a user can be retrieved by email."""
        user = User(
            username="emailuser",
            email="unique@example.com",
            password_hash=hash_password("password123"),
        )
        
        clean_db.add(user)
        clean_db.commit()
        
        # Retrieve by email
        retrieved = clean_db.query(User).filter(User.email == "unique@example.com").first()
        
        assert retrieved is not None
        assert retrieved.id == user.id


class TestDuplicateRejection:
    """Test suite for database constraint enforcement."""
    
    def test_duplicate_username_rejected(self, clean_db):
        """
        CRITICAL TEST: Verify that duplicate usernames are rejected by database constraint.
        
        This ensures uniqueness is enforced at the database level,
        not just in application code.
        """
        # Create first user
        user1 = User(
            username="duplicateuser",
            email="user1@example.com",
            password_hash=hash_password("password123"),
        )
        clean_db.add(user1)
        clean_db.commit()
        
        # Try to create second user with same username
        user2 = User(
            username="duplicateuser",  # Same username!
            email="user2@example.com",  # Different email
            password_hash=hash_password("password456"),
        )
        clean_db.add(user2)
        
        # Should raise IntegrityError due to unique constraint
        with pytest.raises(IntegrityError) as exc_info:
            clean_db.commit()
        
        # Verify it's a unique constraint violation
        assert "unique" in str(exc_info.value.orig).lower() or \
               "duplicate" in str(exc_info.value.orig).lower()
        
        # Rollback the failed transaction
        clean_db.rollback()
    
    def test_duplicate_email_rejected(self, clean_db):
        """
        CRITICAL TEST: Verify that duplicate emails are rejected by database constraint.
        
        This ensures uniqueness is enforced at the database level,
        not just in application code.
        """
        # Create first user
        user1 = User(
            username="user1",
            email="duplicate@example.com",
            password_hash=hash_password("password123"),
        )
        clean_db.add(user1)
        clean_db.commit()
        
        # Try to create second user with same email
        user2 = User(
            username="user2",  # Different username
            email="duplicate@example.com",  # Same email!
            password_hash=hash_password("password456"),
        )
        clean_db.add(user2)
        
        # Should raise IntegrityError due to unique constraint
        with pytest.raises(IntegrityError) as exc_info:
            clean_db.commit()
        
        # Verify it's a unique constraint violation
        assert "unique" in str(exc_info.value.orig).lower() or \
               "duplicate" in str(exc_info.value.orig).lower()
        
        # Rollback the failed transaction
        clean_db.rollback()
    
    def test_same_password_different_users_allowed(self, clean_db):
        """Verify that multiple users can have the same password."""
        shared_password = "SharedPassword123!"
        
        user1 = User(
            username="user1",
            email="user1@example.com",
            password_hash=hash_password(shared_password),
        )
        
        user2 = User(
            username="user2",
            email="user2@example.com",
            password_hash=hash_password(shared_password),
        )
        
        clean_db.add(user1)
        clean_db.add(user2)
        clean_db.commit()
        
        # Both users should exist
        assert user1.id is not None
        assert user2.id is not None
        
        # But their hashes should be different (due to different salts)
        assert user1.password_hash != user2.password_hash
        
        # Both should verify against the same password
        assert verify_password(shared_password, user1.password_hash)
        assert verify_password(shared_password, user2.password_hash)


class TestPasswordSecurity:
    """Test suite for password security in database operations."""
    
    def test_password_is_hashed_not_plain_text(self, clean_db):
        """Verify that password is stored as hash, not plain text."""
        plain_password = "MySecretPassword123!"
        
        user = User(
            username="secureuser",
            email="secure@example.com",
            password_hash=hash_password(plain_password),
        )
        
        clean_db.add(user)
        clean_db.commit()
        clean_db.refresh(user)
        
        # Password hash should NOT equal the plain password
        assert user.password_hash != plain_password
        
        # Password hash should be a bcrypt hash
        assert user.password_hash.startswith("$2b$")
    
    def test_password_verification_after_database_round_trip(self, clean_db):
        """Verify that password verification works after database storage."""
        plain_password = "DatabaseRoundTrip123!"
        
        user = User(
            username="roundtripuser",
            email="roundtrip@example.com",
            password_hash=hash_password(plain_password),
        )
        
        clean_db.add(user)
        clean_db.commit()
        
        # Clear session cache to force database read
        clean_db.expire_all()
        
        # Retrieve user from database
        retrieved = clean_db.query(User).filter(User.username == "roundtripuser").first()
        
        # Verify password still works
        assert verify_password(plain_password, retrieved.password_hash)
        assert not verify_password("wrong_password", retrieved.password_hash)


class TestUserReadSchemaIntegration:
    """Test suite for UserRead schema with real database objects."""
    
    def test_user_read_from_database_object(self, clean_db):
        """Verify that UserRead can be created from a database User object."""
        user = User(
            username="schemauser",
            email="schema@example.com",
            password_hash=hash_password("password123"),
        )
        
        clean_db.add(user)
        clean_db.commit()
        clean_db.refresh(user)
        
        # Create UserRead from database object
        user_read = UserRead.model_validate(user)
        
        # Verify fields are correct
        assert user_read.id == user.id
        assert user_read.username == user.username
        assert user_read.email == user.email
        assert user_read.created_at is not None
    
    def test_user_read_excludes_password_hash_from_db_object(self, clean_db):
        """
        CRITICAL TEST: Verify that UserRead does NOT expose password_hash from database.
        
        Even when created from a real database object that has password_hash,
        the UserRead schema must not include it.
        """
        user = User(
            username="hiddenpassuser",
            email="hidden@example.com",
            password_hash=hash_password("secret_password"),
        )
        
        clean_db.add(user)
        clean_db.commit()
        clean_db.refresh(user)
        
        # Verify the database object HAS password_hash
        assert user.password_hash is not None
        assert user.password_hash.startswith("$2b$")
        
        # Create UserRead from database object
        user_read = UserRead.model_validate(user)
        
        # Verify UserRead does NOT expose password_hash
        serialized = user_read.model_dump()
        assert "password_hash" not in serialized
        assert "password" not in serialized
        
        json_output = user_read.model_dump_json()
        assert "password" not in json_output.lower()
        assert "hash" not in json_output.lower()


class TestDatabaseConstraints:
    """Test suite for verifying database-level constraints."""
    
    def test_username_cannot_be_null(self, clean_db):
        """Verify that username cannot be NULL."""
        with pytest.raises(IntegrityError):
            user = User(
                username=None,  # NULL username
                email="null@example.com",
                password_hash=hash_password("password123"),
            )
            clean_db.add(user)
            clean_db.commit()
        
        clean_db.rollback()
    
    def test_email_cannot_be_null(self, clean_db):
        """Verify that email cannot be NULL."""
        with pytest.raises(IntegrityError):
            user = User(
                username="nullemailuser",
                email=None,  # NULL email
                password_hash=hash_password("password123"),
            )
            clean_db.add(user)
            clean_db.commit()
        
        clean_db.rollback()
    
    def test_password_hash_cannot_be_null(self, clean_db):
        """Verify that password_hash cannot be NULL."""
        with pytest.raises(IntegrityError):
            user = User(
                username="nullhashuser",
                email="nullhash@example.com",
                password_hash=None,  # NULL password_hash
            )
            clean_db.add(user)
            clean_db.commit()
        
        clean_db.rollback()
