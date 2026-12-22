"""PostgreSQL uniqueness serializes bootstrap races; the use case owns commit."""
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from travel_concierge_database.models.accounts import Account
from travel_concierge_domain.accounts import AccountBootstrap, AccountData


class SqlAccountRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _data(row: Account) -> AccountData:
        return AccountData(id=row.id, active=row.active)

    def get(self, issuer: str, subject: str) -> AccountData | None:
        row = self.session.execute(select(Account).where(
            Account.issuer == issuer, Account.subject == subject,
        )).scalar_one_or_none()
        return self._data(row) if row is not None else None

    def create_or_get(self, issuer: str, subject: str) -> AccountBootstrap:
        row = self.session.execute(insert(Account).values(
            id=uuid4(), issuer=issuer, subject=subject,
        ).on_conflict_do_nothing(constraint="uq_accounts_issuer_subject").returning(Account)).scalar_one_or_none()
        if row is not None:
            return AccountBootstrap(self._data(row), created=True)
        # READ COMMITTED obtains a new statement snapshot after a conflicting
        # INSERT commits. No exception/retry or extra transaction is necessary.
        existing = self.get(issuer, subject)
        if existing is None:
            raise RuntimeError("Account conflict could not be resolved.")
        return AccountBootstrap(existing, created=False)
