"""Shared pytest fixtures for backend tests.

These fixtures simulate the AWS Lambda environment locally:

- ``mock_aws`` (moto) intercepts boto3 calls and emulates DynamoDB in memory.
- ``dynamodb_client`` is the mocked boto3 client.
- ``users_table`` provisions the ``users`` table to match the production schema.
- ``load_event`` loads sample Lambda events from ``tests/fixtures``.
"""
import json
import os
from pathlib import Path

import boto3
import pytest
from moto import mock_aws

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
TABLE_NAME = "users"
EMAIL_INDEX_NAME = "email-index"
SPENDING_AUDITS_TABLE_NAME = "spending_audits"


@pytest.fixture
def dynamodb_client(monkeypatch):
    """A boto3 DynamoDB client pointed at a moto mock backend."""
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")

    with mock_aws():
        client = boto3.client("dynamodb", region_name="us-east-1")
        yield client

@pytest.fixture
def load_event():
    """Return a loader for sample Lambda events stored in ``tests/fixtures``."""

    def _load(filename: str) -> dict:
        path = FIXTURES_DIR / filename
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    return _load

@pytest.fixture
def users_table(dynamodb_client, monkeypatch):
    """Create the ``users`` table and expose the underlying client."""
    monkeypatch.setenv("USERS_TABLE", TABLE_NAME)
    monkeypatch.setenv("USERS_EMAIL_INDEX", EMAIL_INDEX_NAME)

    dynamodb_client.create_table(
        TableName=TABLE_NAME,
        KeySchema=[{"AttributeName": "user_id", "KeyType": "HASH"}],
        AttributeDefinitions=[
            {"AttributeName": "user_id", "AttributeType": "S"},
            {"AttributeName": "email", "AttributeType": "S"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": EMAIL_INDEX_NAME,
                "KeySchema": [{"AttributeName": "email", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        BillingMode="PAY_PER_REQUEST",
    )

    yield dynamodb_client


@pytest.fixture
def seed_user(users_table):
    """Create a known user in the mocked ``users`` table for login tests."""
    from shared.db.repos.user import create_user

    return create_user(
        name="Scott",
        email="scott@example.com",
        password="My_secure_password123",
    )


@pytest.fixture
def spending_audits_table(dynamodb_client, monkeypatch):
    """Create the ``spending_audits`` table and expose the underlying client."""
    monkeypatch.setenv("SPENDING_AUDITS_TABLE", SPENDING_AUDITS_TABLE_NAME)

    dynamodb_client.create_table(
        TableName=SPENDING_AUDITS_TABLE_NAME,
        KeySchema=[
            {"AttributeName": "user_id", "KeyType": "HASH"},
            {"AttributeName": "audit_id", "KeyType": "RANGE"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "user_id", "AttributeType": "S"},
            {"AttributeName": "audit_id", "AttributeType": "S"},
        ],
        BillingMode="PAY_PER_REQUEST",
    )

    yield dynamodb_client

@pytest.fixture
def seed_spending_audit(spending_audits_table):
    """Create a known spending audit in the mocked ``spending_audits`` table for update tests."""
    from shared.db.repos.spending_audit import create_spending_audit

    return create_spending_audit(
        user_id="test-user-1",
        date="2026-11",
        items=[
            {"payee": "Grocery Store", "amount": 42.50, "category": "Groceries", "necessary": "yes", "notes": "Weekly shop"},
            {"payee": "Coffee Shop", "amount": 5.75, "category": "Dining", "necessary": "no", "notes": "Latte"},
        ],
    )