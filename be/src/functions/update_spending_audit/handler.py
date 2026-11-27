"""AWS Lambda handler for the ``update_spending_audit`` function.

Invoked by API Gateway for ``PUT /spending-audits``.
"""
import json

from shared.db.exceptions import RecordNotFoundError
from shared.db.repos.spending_audit import (
    update_spending_audit,
    get_spending_audit,
)


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event=None, context=None):
    """Update a spending audit's items and/or date from an API Gateway event."""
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
        audit_id = body.get("audit_id")

        if not user_id or not audit_id:
            return _response(400, {"error": "Missing required field(s): user_id, audit_id"})

        items = body.get("items")
        date = body.get("date")

        if items is None and date is None:
            return _response(400, {"error": "Nothing to update: provide items and/or date"})

        if items is not None and not isinstance(items, list):
            return _response(400, {"error": "items must be a list"})

        # Detect a no-op update (same items, no date change).
        current = get_spending_audit(user_id, audit_id)
        if current is None:
            raise RecordNotFoundError(f"Spending audit {audit_id} not found")

        same_items = items is None or items == [i for i in current.items]
        same_date = date is None or date == current.date

        if same_items and same_date:
            return _response(200, {"message": "No changes detected in items."})

        audit = update_spending_audit(
            user_id=user_id,
            audit_id=audit_id,
            items=items,
            date=date,
        )
        return _response(200, audit.dict())
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})
    except RecordNotFoundError:
        return _response(404, {"error": "Spending audit not found"})
    except ValueError as exc:
        return _response(400, {"error": str(exc)})
    except Exception as exc:  # pragma: no cover - last-resort guard
        return _response(500, {"error": str(exc)})


if __name__ == "__main__":  # pragma: no cover
    print(handler())