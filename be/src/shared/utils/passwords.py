"""Password hashing utilities using bcrypt."""
import string

import bcrypt

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 72  # bcrypt truncates input at 72 bytes


def hash_password(password: str) -> str:
    """Hash a password using bcrypt.
    
    Args:
        password: The plain text password to hash.
        
    Returns:
        The hashed password as a UTF-8 encoded string.
    """
    # Generate a salt and hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a hash.
    
    Args:
        password: The plain text password to verify.
        password_hash: The hashed password to check against.
        
    Returns:
        True if the password matches, False otherwise.
    """
    return bcrypt.checkpw(
        password.encode('utf-8'),
        password_hash.encode('utf-8')
    )


def validate_new_password(password: str) -> list[str]:
    """Validate a new password against the password policy.

    A valid password must:
      - be at least ``MIN_PASSWORD_LENGTH`` characters long
      - be at most ``MAX_PASSWORD_LENGTH`` characters long
      - contain at least one uppercase letter
      - contain at least one lowercase letter
      - contain at least one number
      - contain at least one special character

    Args:
        password: The plain text password to validate.

    Returns:
        A list of human-readable error messages. An empty list means the
        password is valid.
    """
    errors = []

    if len(password) < MIN_PASSWORD_LENGTH:
        errors.append(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
        )
    if len(password) > MAX_PASSWORD_LENGTH:
        errors.append(
            f"Password must be at most {MAX_PASSWORD_LENGTH} characters long."
        )

    if not any(char.isupper() for char in password):
        errors.append("Password must contain at least one uppercase letter.")
    if not any(char.islower() for char in password):
        errors.append("Password must contain at least one lowercase letter.")
    if not any(char.isdigit() for char in password):
        errors.append("Password must contain at least one number.")
    if not any(char in string.punctuation for char in password):
        errors.append("Password must contain at least one special character.")

    return errors
