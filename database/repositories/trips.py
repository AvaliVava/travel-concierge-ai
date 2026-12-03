"""Parameterized create/get operations; never commit or return an ORM entity."""
from uuid import UUID

from sqlalchemy.orm import Session

from travel_concierge_database.models import TripDraft
from travel_concierge_domain.trips import TripDraftData


class TripDraftRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _data(row: TripDraft) -> TripDraftData:
        return TripDraftData(id=row.id, label=row.label, created_at=row.created_at)

    def create(self, label: str) -> TripDraftData:
        row = TripDraft(label=label)
        self.session.add(row)
        self.session.flush()
        self.session.refresh(row)
        return self._data(row)

    def get(self, trip_id: UUID) -> TripDraftData | None:
        row = self.session.get(TripDraft, trip_id)
        return self._data(row) if row is not None else None
