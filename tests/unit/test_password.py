"""
Unit Tests for Password Hashing Module

These tests verify that the password hashing implementation is secure
and functions correctly. Tests run without any external dependencies.

Test Coverage:
- Hash uniqueness (same input produces different hashes)
- Password verification (correct passwords verify)
- Password rejection (wrong passwords don't verify)
- Hash format validation (bcrypt format)
"""

import pytest

from app.security.password import hash_password, verify_password


class TestPasswordHashing:
    """Test suite for the hash_password function."""
    
    def test_hash_password_returns_string(self):
        """Verify that hash_password returns a string."""
        result = hash_password("testpassword123")
        assert isinstance(result, str)
    
    def test_hash_password_produces_bcrypt_format(self):
        """
        Verify that the hash is in bcrypt format.
        
        Bcrypt hashes start with $2b$ (or $2a$, $2y$) followed by
        the cost factor, then the salt and hash.
        """
        result = hash_password("testpassword123")
        
        # Bcrypt hashes should start with $2b$ (bcrypt version 2b)
        assert result.startswith("$2b$"), "Hash should be bcrypt format"
        
        # Bcrypt hashes are always 60 characters
        assert len(result) == 60, "Bcrypt hash should be 60 characters"
    
    def test_hash_password_produces_different_hashes_for_same_input(self):
        """
        CRITICAL TEST: Same password must produce different hashes.
        
        This is a security requirement! Each hash includes a random salt,
        so the same password hashed twice should produce different results.
        This prevents attackers from identifying users with the same password.
        """
        password = "SamePassword123!"
        
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        hash3 = hash_password(password)
        
        # All three hashes should be different
        assert hash1 != hash2, "Same password must produce different hashes"
        assert hash2 != hash3, "Same password must produce different hashes"
        assert hash1 != hash3, "Same password must produce different hashes"
    
    def test_hash_password_handles_special_characters(self):
        """Verify that passwords with special characters are handled correctly."""
        special_passwords = [
            "p@$$w0rd!#$%",
            "пароль123",  # Cyrillic characters
            "密码123456",  # Chinese characters
            "emoji🔐🔑password",
            "spaces in password",
            "tabs\tand\nnewlines",
        ]
        
        for password in special_passwords:
            hashed = hash_password(password)
            assert hashed.startswith("$2b$")
            assert verify_password(password, hashed)
    
    def test_hash_password_handles_long_passwords(self):
        """
        Verify handling of long passwords.
        
        Note: bcrypt has a 72-byte limit on password length.
        Longer passwords are truncated (by design).
        """
        long_password = "a" * 100
        hashed = hash_password(long_password)
        
        assert hashed.startswith("$2b$")
        # The password should still verify
        assert verify_password(long_password, hashed)


class TestPasswordVerification:
    """Test suite for the verify_password function."""
    
    def test_verify_password_returns_true_for_correct_password(self):
        """Verify that correct passwords return True."""
        password = "CorrectPassword123!"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_returns_false_for_wrong_password(self):
        """Verify that incorrect passwords return False."""
        correct_password = "CorrectPassword123!"
        wrong_password = "WrongPassword456!"
        
        hashed = hash_password(correct_password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_verify_password_is_case_sensitive(self):
        """Verify that password verification is case-sensitive."""
        password = "CaseSensitive123"
        hashed = hash_password(password)
        
        # Different case should fail
        assert verify_password("casesensitive123", hashed) is False
        assert verify_password("CASESENSITIVE123", hashed) is False
        assert verify_password("CaseSensitive123", hashed) is True
    
    def test_verify_password_handles_empty_string(self):
        """Verify that empty strings are handled safely."""
        # Hash an empty string (this is allowed by bcrypt)
        hashed = hash_password("")
        
        assert verify_password("", hashed) is True
        assert verify_password("not_empty", hashed) is False
    
    def test_verify_password_returns_false_for_invalid_hash(self):
        """
        Verify that invalid hashes return False, not an exception.
        
        This is important for security - we don't want to leak
        information about hash format through exceptions.
        """
        invalid_hashes = [
            "not_a_valid_hash",
            "$2b$12$invalid",
            "",
            "12345678901234567890",
        ]
        
        for invalid_hash in invalid_hashes:
            # Should return False, not raise an exception
            result = verify_password("anypassword", invalid_hash)
            assert result is False, f"Invalid hash '{invalid_hash}' should return False"
    
    def test_verify_password_constant_time_comparison(self):
        """
        Verify that the verification function completes without error.
        
        Note: True constant-time testing requires specialized tools.
        This test verifies basic functionality only.
        """
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        # Run multiple times to ensure consistent behavior
        for _ in range(100):
            assert verify_password(password, hashed) is True
            assert verify_password("wrong", hashed) is False


class TestSecurityProperties:
    """Test suite for verifying security properties of the implementation."""
    
    def test_different_passwords_produce_different_hashes(self):
        """Verify that different passwords produce different hashes."""
        passwords = ["password1", "password2", "password3"]
        hashes = [hash_password(p) for p in passwords]
        
        # All hashes should be unique
        assert len(set(hashes)) == len(passwords)
    
    def test_hash_does_not_contain_password(self):
        """Verify that the password is not visible in the hash."""
        password = "mysecretpassword"
        hashed = hash_password(password)
        
        assert password not in hashed
        assert password.encode().hex() not in hashed
    
    def test_cost_factor_is_adequate(self):
        """
        Verify that the cost factor is at least 12 (OWASP recommendation).
        
        The cost factor is the number after the second $ in the hash.
        Format: $2b$[cost]$[salt+hash]
        """
        hashed = hash_password("testpassword")
        
        # Extract cost factor from hash
        parts = hashed.split("$")
        cost_factor = int(parts[2])
        
        assert cost_factor >= 12, f"Cost factor {cost_factor} is below OWASP minimum of 12"
