"""AWS Lambda handler for the ``create_spending_audit`` function.

Invoked by API Gateway for ``POST /spending-audits``.
"""
import json

from shared.db.repos.spending_audit import create_spending_audit


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event=None, context=None):
    """Create a monthly spending audit from an API Gateway proxy event."""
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

        user_id = body.get("user_id")
        date = body.get("date")
        items = body.get("items")

        if not user_id or not date:
            return _response(400, {"error": "Missing required field(s): user_id, date"})

        if not isinstance(items, list):
            return _response(400, {"error": "items must be a list"})

        audit = create_spending_audit(user_id=user_id, date=date, items=items)
        return _response(201, audit.dict())
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})
    except ValueError as exc:
        return _response(400, {"error": str(exc)})
    except Exception as exc:  # pragma: no cover - last-resort guard
        return _response(500, {"error": str(exc)})


if __name__ == "__main__":  # pragma: no cover
    print(handler())