from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from fastapi import Query

from app.core.enums import PrioriteColis, StatutColis
from app.modules.parcels.models import Colis

ParcelSort = Literal["id", "date_creation", "priorite", "poids", "statut", "ville_destination"]


@dataclass
class ParcelFilters:
    statut: StatutColis | None = Query(None)
    priorite: PrioriteColis | None = Query(None)
    ville_destination: str | None = Query(None)
    zone_id: int | None = Query(None)
    livreur_id: int | None = Query(None)
    client_expediteur_id: int | None = Query(None)
    destinataire_id: int | None = Query(None)
    date_from: datetime | None = Query(None)
    date_to: datetime | None = Query(None)

    def conditions(self) -> list:
        equals = (
            "statut",
            "priorite",
            "ville_destination",
            "zone_id",
            "livreur_id",
            "client_expediteur_id",
            "destinataire_id",
        )
        result = [getattr(Colis, f) == getattr(self, f) for f in equals if getattr(self, f) is not None]
        if self.date_from:
            result.append(Colis.date_creation >= self.date_from)
        if self.date_to:
            result.append(Colis.date_creation <= self.date_to)
        return result
