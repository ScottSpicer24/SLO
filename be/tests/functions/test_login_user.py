"""Tests for the login_user Lambda handler."""
import json

from functions.login_user.handler import handler

# Seed user create a table and adds a dummy user
def test_login_user_success(seed_user, load_event):
    event = load_event("api_gateway_login_user.json")

    response = handler(event, None)

    assert response["statusCode"] == 200
    assert response["headers"]["Content-Type"] == "application/json"

    body = json.loads(response["body"])
    assert body["message"] == "Login successful"


def test_login_user_invalid_password(seed_user, load_event):
    event = load_event("api_gateway_login_user.json")
    event["body"] = json.dumps({"email": "scott@example.com", "password": "wrong_password"})
    response = handler(event, None)
    assert response["statusCode"] == 401
    assert response["headers"]["Content-Type"] == "application/json"
    body = json.loads(response["body"])
    assert body["message"] == "Invalid email or password"

# No user needed so just  pass in the users_table fixture to create an empty table
def test_login_user_nonexistent_email(users_table, load_event):
    event = load_event("api_gateway_login_user.json")
    event["body"] = json.dumps({"email": "nonexistent@example.com", "password": "any_password"})
    response = handler(event, None)
    assert response["statusCode"] == 401
    assert response["headers"]["Content-Type"] == "application/json"
    body = json.loads(response["body"])
    assert body["message"] == "Invalid email or password"