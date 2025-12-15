"""
Password Hashing and Verification Module

This module provides secure password hashing using bcrypt, a modern,
slow hashing algorithm specifically designed for password storage.

Why bcrypt?
-----------
1. SLOW BY DESIGN: Bcrypt is intentionally slow, taking ~100ms to hash.
   This makes brute-force attacks impractical (billions of years to crack).

2. BUILT-IN SALT: Each hash includes a unique random salt, preventing:
   - Rainbow table attacks (precomputed hash lookups)
   - Identical passwords from having identical hashes

3. CONFIGURABLE WORK FACTOR: The cost factor can be increased over time
   as hardware improves, maintaining security against faster attacks.

4. INDUSTRY STANDARD: Used by major platforms (Django, Rails, etc.)
   and recommended by security experts (OWASP, NIST).

Security Best Practices Implemented:
------------------------------------
- Passwords are NEVER stored in plain text
- Passwords are NEVER logged or printed
- Each password gets a unique salt
- Work factor is set high enough to be secure but not cause UX issues
- Constant-time comparison prevents timing attacks

Usage:
------
    from app.security.password import hash_password, verify_password
    
    # Hash a password for storage
    hashed = hash_password("user_password")
    
    # Verify a password during login
    is_valid = verify_password("user_password", hashed)
"""

import bcrypt

# OWASP recommends 12 as minimum work factor (2^12 = 4096 iterations)
# Each increment doubles the computation time
BCRYPT_ROUNDS = 12


def hash_password(plain_password: str) -> str:
    """
    Hash a plain text password using bcrypt.
    
    This function takes a plain text password and returns a secure
    bcrypt hash that can be safely stored in the database.
    
    Args:
        plain_password: The user's plain text password
        
    Returns:
        str: A bcrypt hash string (60 characters)
             Format: $2b$12$[22 char salt][31 char hash]
    
    Security Notes:
        - The returned hash includes the algorithm, cost factor, and salt
        - Each call with the same password produces a DIFFERENT hash
          (due to random salt generation)
        - This is intentional and correct behavior
        - Passwords longer than 72 bytes are truncated (bcrypt limitation)
          72 bytes is still extremely secure (2^576 possible combinations)
    
    Example:
        >>> hashed = hash_password("MySecurePassword123!")
        >>> # Hash looks like: $2b$12$LQv3c1yqBwlV...
        >>> # The $2b$ indicates bcrypt
        >>> # The $12$ indicates 12 rounds (cost factor)
    """
    # Convert password to bytes (bcrypt requires bytes)
    password_bytes = plain_password.encode('utf-8')
    
    # Bcrypt has a 72-byte limit; truncate if necessary
    # This is secure because 72 bytes provides ample entropy
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    
    # Generate salt and hash the password
    # The salt is automatically included in the output
    salt = bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(password_bytes, salt)
    
    # Return as string for database storage
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a bcrypt hash.
    
    This function is used during login to check if the provided
    password matches the stored hash.
    
    Args:
        plain_password: The password provided by the user during login
        hashed_password: The bcrypt hash stored in the database
        
    Returns:
        bool: True if the password matches, False otherwise
    
    Security Notes:
        - Uses constant-time comparison to prevent timing attacks
        - Timing attacks could otherwise reveal password length or content
        - The salt is extracted from the hash automatically
        - Invalid hashes return False (no exceptions exposed to user)
        - Passwords longer than 72 bytes are truncated to match hash_password
    
    Example:
        >>> hashed = hash_password("MySecurePassword123!")
        >>> verify_password("MySecurePassword123!", hashed)
        True
        >>> verify_password("WrongPassword", hashed)
        False
    """
    try:
        # Convert both to bytes
        password_bytes = plain_password.encode('utf-8')
        hash_bytes = hashed_password.encode('utf-8')
        
        # Bcrypt has a 72-byte limit; truncate to match hash_password behavior
        if len(password_bytes) > 72:
            password_bytes = password_bytes[:72]
        
        # bcrypt.checkpw performs constant-time comparison
        return bcrypt.checkpw(password_bytes, hash_bytes)
    except (ValueError, TypeError):
        # Invalid hash format - return False for security
        # We don't want to expose hash validation errors to attackers
        return False

