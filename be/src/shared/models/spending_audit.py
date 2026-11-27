from dataclasses import asdict, dataclass, field


@dataclass
class AuditItem:
    """A single diary entry: who was paid, how much, and why."""

    payee: str
    amount: float
    category: str
    necessary: str
    notes: str = ""

    def dict(self) -> dict:
        return asdict(self)


@dataclass
class SpendingAudit:
    """A user's monthly spending diary.

    ``user_id`` is the partition key and ``audit_id`` is the sort key, so a
    user can hold more than one audit. The line items live inline on the item
    as a list of ``AuditItem`` dictionaries.
    """

    user_id: str
    audit_id: str
    date: str
    items: list[dict] = field(default_factory=list)

    def dict(self) -> dict:
        return asdict(self)