"""AWS Lambda handler for the ``create_user`` function.

Invoked by API Gateway for ``POST /users``.
"""
import json

from shared.db.repos.user import create_user
from shared.utils.passwords import validate_new_password


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event=None, context=None):
    """Create a user from an API Gateway proxy event."""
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

        name = body.get("name")
        email = body.get("email")
        pw = body.get("password")

        if not name or not email or not pw:
            return _response(400, {"error": "Missing required field(s): name, email, password"})

        errors = validate_new_password(pw)
        if errors:
            return _response(400, {"error": errors})

        user = create_user(name=name, email=email, password=pw)
        return _response(201, user.dict())
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})
    except Exception as exc:  # pragma: no cover - last-resort guard
        return _response(500, {"error": str(exc)})


if __name__ == "__main__":  # pragma: no cover
    print(handler())