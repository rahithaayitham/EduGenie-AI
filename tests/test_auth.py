"""
Unit Tests for Authentication and Password Hashing
"""

import pytest
import os
from authentication.password import generate_salt, hash_password, verify_password
from authentication.register import validate_registration_input, register_user
from authentication.login import authenticate_user

def test_password_hashing():
    salt = generate_salt()
    pwd = "SecretPassword123!"
    h1 = hash_password(pwd, salt)
    assert len(h1) == 64  # SHA256 hex digest length
    assert verify_password(pwd, h1, salt) is True
    assert verify_password("WrongPassword", h1, salt) is False

def test_registration_validation():
    # Valid input
    ok, msg = validate_registration_input("John Doe", "john@example.com", "pass1234", "pass1234")
    assert ok is True
    assert msg == ""

    # Short name
    ok, msg = validate_registration_input("J", "john@example.com", "pass1234", "pass1234")
    assert ok is False

    # Invalid email
    ok, msg = validate_registration_input("John Doe", "invalid-email", "pass1234", "pass1234")
    assert ok is False

    # Short password
    ok, msg = validate_registration_input("John Doe", "john@example.com", "123", "123")
    assert ok is False

    # Mismatched passwords
    ok, msg = validate_registration_input("John Doe", "john@example.com", "pass1234", "pass5678")
    assert ok is False

def test_user_registration_and_login():
    test_email = f"student_test_{os.urandom(4).hex()}@edugenie.ai"
    ok, msg, user_id = register_user(
        name="Alex Student",
        email=test_email,
        password="ValidPassword999!",
        confirm_password="ValidPassword999!",
        skill_level="Intermediate",
        preferred_language="English"
    )
    assert ok is True
    assert user_id is not None
    assert user_id > 0

    # Duplicate registration should fail
    dup_ok, dup_msg, _ = register_user(
        name="Alex Student Duplicate",
        email=test_email,
        password="AnotherPassword",
        confirm_password="AnotherPassword"
    )
    assert dup_ok is False

    # Successful login
    auth_ok, auth_msg, user = authenticate_user(test_email, "ValidPassword999!")
    assert auth_ok is True
    assert user is not None
    assert user["email"] == test_email
    assert user["name"] == "Alex Student"
    assert "password_hash" not in user
    assert "salt" not in user

    # Wrong password
    fail_ok, fail_msg, fail_user = authenticate_user(test_email, "WrongPassword")
    assert fail_ok is False
    assert fail_user is None
