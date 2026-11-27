"""Tests for the create_spending_audit Lambda handler."""
import json

from functions.create_spending_audit.handler import handler
from shared.db import tables


def test_create_spending_audit_success(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")

    response = handler(event, None)

    assert response["statusCode"] == 201
    assert response["headers"]["Content-Type"] == "application/json"

    body = json.loads(response["body"])
    assert body["user_id"] == "test-user-1"
    assert body["date"] == "2026-11"
    assert body["audit_id"]
    assert len(body["items"]) == 2
    assert body["items"][0]["payee"] == "Grocery Store"
    assert body["items"][0]["amount"] == 42.5

    # Confirm the audit was actually persisted to the (mocked) table.
    stored = spending_audits_table.get_item(
        TableName=tables.get_spending_audits_table_name(),
        Key={"user_id": {"S": "test-user-1"}, "audit_id": {"S": body["audit_id"]}},
    )
    assert stored["Item"]["user_id"]["S"] == "test-user-1"
    assert stored["Item"]["date"]["S"] == "2026-11"
    assert len(stored["Item"]["items"]["L"]) == 2


def test_create_spending_audit_missing_user_id(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = json.dumps({
        "date": "2026-11",
        "items": [{"payee": "Grocery Store", "amount": 10.0, "category": "Groceries", "necessary": "yes"}],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "user_id" in json.loads(response["body"])["error"]


def test_create_spending_audit_missing_date(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": "test-user-1",
        "items": [{"payee": "Grocery Store", "amount": 10.0, "category": "Groceries", "necessary": "yes"}],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "date" in json.loads(response["body"])["error"]


def test_create_spending_audit_items_not_list(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = json.dumps({"user_id": "test-user-1", "date": "2026-11", "items": "not-a-list"})

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "items must be a list" in json.loads(response["body"])["error"]


def test_create_spending_audit_empty_body(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = json.dumps({})

    response = handler(event, None)

    assert response["statusCode"] == 400


def test_create_spending_audit_invalid_json(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = "not valid json {"

    response = handler(event, None)

    assert response["statusCode"] == 400

def test_create_spending_audit_with_existing_audit(spending_audits_table, load_event):
    # Multiple audits per user are allowed (each gets its own audit_id).
    initial_event = load_event("api_gateway_create_spending_audit.json")
    first = handler(initial_event, None)
    assert first["statusCode"] == 201

    # A second audit for the same user/date gets a distinct audit_id.
    duplicate_event = load_event("api_gateway_create_spending_audit.json")
    response = handler(duplicate_event, None)

    assert response["statusCode"] == 201
    first_id = json.loads(first["body"])["audit_id"]
    second_id = json.loads(response["body"])["audit_id"]
    assert first_id != second_id

def test_create_spending_audit_with_invalid_item_amount(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": "test-user-1",
        "date": "2026-11",
        "items": [{"payee": "Grocery Store", "amount": -10.0, "category": "Groceries", "necessary": "yes"}],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "Invalid item amount" in json.loads(response["body"])["error"]

def test_create_spending_audit_with_missing_required_item_fields(spending_audits_table, load_event):
    event = load_event("api_gateway_create_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": "test-user-1",
        "date": "2026-11",
        "items": [{"payee": "Grocery Store", "amount": 10.0, "category": "Groceries"}],  # Missing 'necessary' field and 'notes' field
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "Missing required field(s)" in json.loads(response["body"])["error"]