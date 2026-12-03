"""Narrow synthetic draft contracts, with no HTTP or ORM dependencies."""
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class TripDraftData:
    id: UUID
    label: str
    created_at: datetime


class DraftRepository(Protocol):
    def create(self, label: str) -> TripDraftData: ...
    def get(self, trip_id: UUID) -> TripDraftData | None: ...


def normalize_label(label: str) -> str:
    if not isinstance(label, str) or not 1 <= len(label.strip()) <= 120:
        raise ValueError("A nonblank draft label of 1-120 characters is required.")
    return label.strip()


def create_draft(repository: DraftRepository, label: str) -> TripDraftData:
    return repository.create(normalize_label(label))
