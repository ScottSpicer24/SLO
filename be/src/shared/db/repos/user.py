"""Data access layer for the ``users`` table."""
import uuid

from boto3.dynamodb.conditions import Key

from shared.db import client, tables
from shared.db.exceptions import RecordNotFoundError
from shared.models.user import User
from shared.utils.passwords import hash_password, verify_password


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

def login_user(email: str, password: str) -> User | None:
    """Authenticate a user by email and password.
    
    Args:
        email: The user's email address.
        password: The plain text password to verify.

    Returns:
        The authenticated User, or ``None`` if the password is incorrect.

    Raises:
        RecordNotFoundError: If no user exists with the given email.
    """
    table = client.get_table(tables.get_users_table_name())
    response = table.query(
        IndexName=tables.get_users_email_index_name(),
        KeyConditionExpression=Key("email").eq(email),
    )
    items = response.get("Items", [])

    if not items:
        raise RecordNotFoundError(f"No user found with email {email}")

    user = User(**items[0])
    if not verify_password(password, user.password_hash):
        return None

    return user
    