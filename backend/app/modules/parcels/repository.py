from typing import Any

from sqlalchemy import case, select

from app.core.enums import PrioriteColis, StatutColis
from app.core.repository import BaseRepository
from app.modules.parcels.history_models import HistoriqueLivraison
from app.modules.parcels.models import Colis

FINAL_STATUSES = (StatutColis.LIVRE, StatutColis.ANNULE)


class ParcelRepository(BaseRepository[Colis]):
    model = Colis
    search_fields = ("numero_suivi", "description", "ville_destination")

    def sort_expression(self, sort_by: str) -> Any:
        if sort_by == "priorite":
            # Sort by business importance, not alphabetically.
            ranks = {priority: rank for rank, priority in enumerate(PrioriteColis)}
            return case(ranks, value=Colis.priorite)
        return super().sort_expression(sort_by)

    def get_by_tracking_number(self, number: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == number.strip().upper()))

    def has_active_for_courier(self, courier_id: int) -> bool:
        statement = select(Colis.id).where(Colis.livreur_id == courier_id, Colis.statut.not_in(FINAL_STATUSES))
        return self.db.scalar(statement.limit(1)) is not None

    def add_history(self, entry: HistoriqueLivraison) -> None:
        self.db.add(entry)
        self.db.flush()
