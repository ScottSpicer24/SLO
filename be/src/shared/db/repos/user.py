"""Data access layer for the ``users`` table."""
import uuid

from shared.db import client, tables
from shared.models.user import User
from shared.utils.passwords import hash_password


def create_user(name: str, email: str, password: str) -> User:
    """Create a new user and persist it to DynamoDB.
    
    Args:
        name: The user's name.
        email: The user's email address.
        password: The plain text password to hash and store.
        
    Returns:
        The created User object.
    """
    user = User(
        user_id=str(uuid.uuid4()),
        name=name,
        email=email,
        password_hash=hash_password(password), # Verification of meeting requirements done in lambda handler
    )

    table = client.get_table(tables.get_users_table_name())
    table.put_item(Item=user.dict())
    
    return user