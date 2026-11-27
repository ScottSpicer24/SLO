"""Data access layer for the ``spending_audits`` table."""
import uuid
from decimal import Decimal

from shared.models.spending_audit import SpendingAudit, AuditItem
from shared.db import client, tables
from shared.db.exceptions import RecordNotFoundError


REQUIRED_ITEM_FIELDS = ("payee", "amount", "category", "necessary")

# central validation
def _normalize_items(items: list[dict]) -> list[dict]:
    """Validate and convert a list of raw item dicts into model dicts.

    Raises:
        ValueError: If ``items`` is not a list, any item is missing a required
            field, or an ``amount`` is not a non-negative number.
    """
    if not isinstance(items, list):
        raise ValueError("items must be a list")

    normalized = []
    for raw in items:
        if not isinstance(raw, dict):
            raise ValueError("each item must be an object")

        missing = [f for f in REQUIRED_ITEM_FIELDS if f not in raw]
        if missing:
            raise ValueError(
                f"Missing required field(s) in item: {', '.join(missing)}"
            )

        try:
            amount = float(raw["amount"])
        except (TypeError, ValueError):
            raise ValueError(f"Invalid item amount: {raw['amount']!r}")

        if amount < 0:
            raise ValueError(f"Invalid item amount: {amount!r} must be non-negative")

        normalized.append(
            AuditItem(
                payee=raw["payee"],
                amount=amount,
                category=raw["category"],
                necessary=raw["necessary"],
                notes=raw.get("notes", ""),
            ).dict()
        )

    return normalized


def _to_dynamo_item(audit: SpendingAudit) -> dict:
    """Convert an audit to a DynamoDB-ready dict, with ``Decimal`` amounts."""
    item = audit.dict()
    for entry in item["items"]:
        entry["amount"] = Decimal(str(entry["amount"]))
    return item


def _audit_from_item(item: dict) -> SpendingAudit:
    """Build a ``SpendingAudit`` from a raw DynamoDB item (Decimal -> float)."""
    entries = []
    for entry in item.get("items", []):
        entry = dict(entry)
        entry["amount"] = float(entry["amount"])
        entries.append(entry)

    return SpendingAudit(
        user_id=item["user_id"],
        audit_id=item["audit_id"],
        date=item["date"],
        items=entries,
    )


def create_spending_audit(user_id: str, date: str, items: list[dict]) -> SpendingAudit:
    """Create a user's spending audit and persist it to DynamoDB.

    ``user_id`` is the partition key and ``audit_id`` (a generated UUID) is the
    sort key, so a user can hold multiple audits. Line items are stored inline,
    so the whole diary is read back with a single ``GetItem``.

    Args:
        user_id: The owning user's id.
        date: The month this audit covers, formatted ``YYYY-MM``.
        items: A list of dicts describing each expense (payee, amount,
            category, necessary, notes).

    Returns:
        The created SpendingAudit object.

    Raises:
        ValueError: If validation fails.
    """
    if not user_id:
        raise ValueError("Missing required field(s): user_id")
    if not date:
        raise ValueError("Missing required field(s): date")

    item_models = _normalize_items(items)

    audit = SpendingAudit(
        user_id=user_id,
        audit_id=str(uuid.uuid4()),
        date=date,
        items=item_models,
    )

    table = client.get_table(tables.get_spending_audits_table_name())
    table.put_item(Item=_to_dynamo_item(audit))

    return audit


def get_spending_audit(user_id: str, audit_id: str) -> SpendingAudit | None:
    """Fetch a single spending audit by its full key.

    Returns ``None`` if no audit exists for the given ``user_id``/``audit_id``.
    """
    table = client.get_table(tables.get_spending_audits_table_name())
    response = table.get_item(Key={"user_id": user_id, "audit_id": audit_id})
    item = response.get("Item")
    return _audit_from_item(item) if item else None


def update_spending_audit(
    user_id: str,
    audit_id: str,
    items: list[dict] | None = None,
    date: str | None = None,
) -> SpendingAudit:
    """Update an existing spending audit's line items and/or date.

    Args:
        user_id: The owning user's id (partition key).
        audit_id: The audit to update (sort key).
        items: If provided, the full replacement list of line items.
        date: If provided, the new month (``YYYY-MM``) to move the audit to.

    Returns:
        The updated SpendingAudit object.

    Raises:
        RecordNotFoundError: If no audit exists for ``user_id``/``audit_id``.
    """
    table = client.get_table(tables.get_spending_audits_table_name())
    response = table.get_item(Key={"user_id": user_id, "audit_id": audit_id})
    item = response.get("Item")

    if not item:
        raise RecordNotFoundError(f"Spending audit {audit_id} not found")

    if date is not None:
        if not date:
            raise ValueError("Missing required field(s): date")
        item["date"] = date

    if items is not None:
        item["items"] = _normalize_items(items)

    table.put_item(
        Item={
            **item,
            "items": [
                {**i, "amount": Decimal(str(i["amount"]))}
                for i in item["items"]
            ],
        }
    )

    return get_spending_audit(user_id, audit_id)