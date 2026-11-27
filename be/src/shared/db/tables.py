"""Table name resolution from environment variables."""
import os


def get_users_table_name() -> str:
    """Return the name of the ``users`` table, overridable via ``USERS_TABLE``."""
    return os.environ.get("USERS_TABLE", "users")

def get_users_email_index_name() -> str:
    """Return the name of the ``email`` GSI on the users table.

    Overridable via ``USERS_EMAIL_INDEX``.
    """
    return os.environ.get("USERS_EMAIL_INDEX", "email-index")


def get_spending_audits_table_name() -> str:
    """Return the name of the ``spending_audits`` table.
    Overridable via ``SPENDING_AUDITS_TABLE``.
    """
    return os.environ.get("SPENDING_AUDITS_TABLE", "spending_audits")