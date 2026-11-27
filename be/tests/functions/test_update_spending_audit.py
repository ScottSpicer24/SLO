"""Tests for the update_spending_audit Lambda handler."""
import json

from functions.update_spending_audit.handler import handler
from shared.db import tables


def test_update_spending_audit_success(seed_spending_audit, spending_audits_table, load_event):
    audit = seed_spending_audit

    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": audit.user_id,
        "audit_id": audit.audit_id,
        "items": [
            {"payee": "Grocery Store", "amount": 42.50, "category": "Groceries", "necessary": "yes", "notes": "Weekly shop"},
            {"payee": "XXXXX", "amount": 999.99, "category": "XXXXXX", "necessary": "XX", "notes": "TEST CHANGE"},
        ],
    })

    response = handler(event, None)

    assert response["statusCode"] == 200
    assert response["headers"]["Content-Type"] == "application/json"

    body = json.loads(response["body"])
    assert body["user_id"] == audit.user_id
    assert body["audit_id"] == audit.audit_id
    assert body["date"] == "2026-11"
    assert body["items"][1]["payee"] == "XXXXX"
    assert body["items"][1]["amount"] == 999.99

    stored = spending_audits_table.get_item(
        TableName=tables.get_spending_audits_table_name(),
        Key={"user_id": {"S": audit.user_id}, "audit_id": {"S": audit.audit_id}},
    )
    assert stored["Item"]["items"]["L"][1]["M"]["payee"]["S"] == "XXXXX"


def test_update_spending_audit_missing_audit_id(seed_spending_audit, load_event):
    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": "test-user-1",
        "items": [
            {"payee": "XXXXX", "amount": 999.99, "category": "XXXXXX", "necessary": "XX", "notes": "TEST CHANGE"},
        ],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "audit_id" in json.loads(response["body"])["error"]


def test_update_spending_audit_missing_user_id(seed_spending_audit, load_event):
    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "audit_id": "test-audit-1",
        "items": [
            {"payee": "XXXXX", "amount": 999.99, "category": "XXXXXX", "necessary": "XX", "notes": "TEST CHANGE"},
        ],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "user_id" in json.loads(response["body"])["error"]


def test_update_spending_audit_items_not_list(seed_spending_audit, load_event):
    audit = seed_spending_audit

    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": audit.user_id,
        "audit_id": audit.audit_id,
        "items": "not-a-list",
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "items must be a list" in json.loads(response["body"])["error"]


def test_update_spending_audit_no_changes(seed_spending_audit, load_event):
    audit = seed_spending_audit

    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": audit.user_id,
        "audit_id": audit.audit_id,
        "items": [
            {"payee": "Grocery Store", "amount": 42.50, "category": "Groceries", "necessary": "yes", "notes": "Weekly shop"},
            {"payee": "Coffee Shop", "amount": 5.75, "category": "Dining", "necessary": "no", "notes": "Latte"},
        ],
    })

    response = handler(event, None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["message"] == "No changes detected in items."


def test_update_spending_audit_missing_required_fields(seed_spending_audit, load_event):
    audit = seed_spending_audit

    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": audit.user_id,
        "audit_id": audit.audit_id,
        "items": [
            {"payee": "Grocery Store", "amount": 42.50, "category": "Groceries", "necessary": "yes", "notes": "Weekly shop"},
            {"payee": "Coffee Shop", "category": "Dining", "necessary": "no", "notes": "Latte"},
        ],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "Missing required field(s)" in json.loads(response["body"])["error"]


def test_update_spending_audit_invalid_item_amount(seed_spending_audit, load_event):
    audit = seed_spending_audit

    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": audit.user_id,
        "audit_id": audit.audit_id,
        "items": [
            {"payee": "Grocery Store", "amount": 42.50, "category": "Groceries", "necessary": "yes", "notes": "Weekly shop"},
            {"payee": "Coffee Shop", "amount": -5.75, "category": "Dining", "necessary": "no", "notes": "Latte"},
        ],
    })

    response = handler(event, None)

    assert response["statusCode"] == 400
    assert "Invalid item amount" in json.loads(response["body"])["error"]


def test_update_spending_audit_change_date(seed_spending_audit, spending_audits_table, load_event):
    audit = seed_spending_audit

    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": audit.user_id,
        "audit_id": audit.audit_id,
        "date": "2026-12",
    })

    response = handler(event, None)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["date"] == "2026-12"


def test_update_spending_audit_not_found(spending_audits_table, load_event):
    event = load_event("api_gateway_update_spending_audit.json")
    event["body"] = json.dumps({
        "user_id": "test-user-1",
        "audit_id": "nonexistent-id",
        "items": [{"payee": "X", "amount": 1.0, "category": "Misc", "necessary": "yes"}],
    })

    response = handler(event, None)

    assert response["statusCode"] == 404
    assert "not found" in json.loads(response["body"])["error"]