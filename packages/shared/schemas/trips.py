"""Approved synthetic draft request/response contracts."""
from datetime import timezone
from typing import Annotated
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, StringConstraints, field_serializer

DraftLabel = Annotated[
    str, StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=120)
]


class TripDraftCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    label: DraftLabel


class TripDraftResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    id: UUID
    label: DraftLabel
    created_at: AwareDatetime

    @field_serializer("created_at")
    def serialize_created_at(self, value: AwareDatetime) -> str:
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
