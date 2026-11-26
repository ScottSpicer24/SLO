"""AWS Lambda handler for the ``login_user`` function.

Invoked by API Gateway for ``POST /users/login``.
"""
import json

from shared.db.exceptions import RecordNotFoundError
from shared.db.repos.user import login_user


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event=None, context=None):
    """Login a user from an API Gateway proxy event."""
    try:
        raw_body = event.get("body") if event else None
        if raw_body is None:
            return _response(400, {"error": "Missing request body"})

        if isinstance(raw_body, str):
            body = json.loads(raw_body)
        else:
            body = raw_body

        if not isinstance(body, dict):
            return _response(400, {"error": "Request body must be a JSON object"})

        email = body.get("email")
        pw = body.get("password")

        if not email or not pw:
            return _response(400, {"error": "Missing required field(s): email, password"})

        try:
            user = login_user(email=email, password=pw)
        except RecordNotFoundError:
            return _response(401, {"message": "Invalid email or password"})

        if user is None:
            return _response(401, {"message": "Invalid email or password"})
        return _response(200, {"message": "Login successful"})
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})
    except Exception as exc:  # pragma: no cover - last-resort guard
        return _response(500, {"error": str(exc)})


if __name__ == "__main__":  # pragma: no cover
    print(handler())