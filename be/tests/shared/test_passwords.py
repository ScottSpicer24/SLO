"""Tests for password validation utilities."""
from shared.utils.passwords import (
    MAX_PASSWORD_LENGTH,
    validate_new_password,
)


def test_valid_password_returns_no_errors():
    assert validate_new_password("ValidPass1!") == []


def test_too_short_password():
    errors = validate_new_password("Ab1!")
    assert any("at least" in error for error in errors)


def test_too_long_password():
    password = "Aa1!" + "x" * MAX_PASSWORD_LENGTH
    errors = validate_new_password(password)
    assert any("at most" in error for error in errors)


def test_missing_uppercase():
    errors = validate_new_password("lowercase1!")
    assert any("uppercase" in error for error in errors)


def test_missing_lowercase():
    errors = validate_new_password("UPPERCASE1!")
    assert any("lowercase" in error for error in errors)


def test_missing_number():
    errors = validate_new_password("NoNumber!")
    assert any("number" in error for error in errors)


def test_missing_special_character():
    errors = validate_new_password("NoSpecial1")
    assert any("special" in error for error in errors)


def test_min_length_boundary_is_valid():
    assert validate_new_password("Aa1!aaaa") == []


def test_max_length_boundary_is_valid():
    password = "Aa1!" + "x" * (MAX_PASSWORD_LENGTH - 4)
    assert validate_new_password(password) == []
