"""Strict, minimal account API payloads; provider identity is never client input."""
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AccountBootstrapRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class AccountResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    id: UUID


class AccountQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
