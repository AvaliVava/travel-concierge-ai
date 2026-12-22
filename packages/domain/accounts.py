"""Explicit account use cases; no HTTP, ORM, provider or configuration discovery."""
from dataclasses import dataclass
import re
from typing import Protocol
from uuid import UUID


class AccountRequired(Exception):
    """An explicit bootstrap is required; no identity data in the diagnostic."""


class AccountDisabled(Exception):
    """Disabled accounts cannot be reactivated through bootstrap."""


@dataclass(frozen=True)
class AccountData:
    id: UUID
    active: bool


@dataclass(frozen=True)
class AccountBootstrap:
    account: AccountData
    created: bool


class AccountRepository(Protocol):
    def create_or_get(self, issuer: str, subject: str) -> AccountBootstrap: ...
    def get(self, issuer: str, subject: str) -> AccountData | None: ...


def _identity(issuer: str, subject: str) -> None:
    # This input must come from the accepted verifier, never request identity fields.
    # An incompatible trusted configuration is an internal error, not a client 422.
    if not (isinstance(issuer, str) and re.fullmatch(r"[!-~]{1,512}", issuer)
            and isinstance(subject, str) and re.fullmatch(r"[!-~]{1,255}", subject)):
        raise ValueError("Verified identity is incompatible with the account contract.")


def bootstrap_account(repository: AccountRepository, issuer: str, subject: str) -> AccountBootstrap:
    _identity(issuer, subject)
    result = repository.create_or_get(issuer, subject)
    if not result.account.active:
        raise AccountDisabled()
    return result


def read_account(repository: AccountRepository, issuer: str, subject: str) -> AccountData:
    _identity(issuer, subject)
    account = repository.get(issuer, subject)
    if account is None:
        raise AccountRequired()
    if not account.active:
        raise AccountDisabled()
    return account
