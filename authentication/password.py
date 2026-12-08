"""
EduGenie AI - Password Security & Cryptographic Hashing
Implements secure PBKDF2-HMAC-SHA256 password hashing with unique cryptographic salt per user.
"""

import hashlib
import os
import secrets
import hmac

ITERATIONS = 100_000

def generate_salt() -> str:
    """Generates a cryptographically strong random salt in hex format."""
    return secrets.token_hex(16)

def hash_password(password: str, salt: str) -> str:
    """Hashes the password with PBKDF2-HMAC-SHA256 and the provided salt."""
    salt_bytes = bytes.fromhex(salt)
    dk = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt_bytes,
        ITERATIONS
    )
    return dk.hex()

def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verifies a plain password against the stored hash and salt using constant-time comparison."""
    computed_hash = hash_password(password, salt)
    return hmac.compare_digest(computed_hash, stored_hash)
