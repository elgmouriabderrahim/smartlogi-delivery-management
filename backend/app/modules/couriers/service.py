from typing import Any

from app.core.exceptions import ConflictError, NotFoundError
from app.core.service import CrudService
from app.modules.couriers.models import Livreur
from app.modules.parcels.repository import ParcelRepository
from app.modules.zones.repository import ZoneRepository


class CourierService(CrudService[Livreur]):
    resource = "Courier"

    def validate(self, values: dict[str, Any], entity: Livreur | None) -> None:
        if "zone_id" not in values:
            return
        zone_id = values["zone_id"]
        if zone_id is not None and ZoneRepository(self.db).get(zone_id) is None:
            raise NotFoundError(f"Zone {zone_id} not found.")
        if entity and zone_id != entity.zone_id and ParcelRepository(self.db).has_active_for_courier(entity.id):
            raise ConflictError("Reassign this courier's active parcels before changing zone.")

    def check_deletable(self, entity: Livreur) -> None:
        if ParcelRepository(self.db).exists(livreur_id=entity.id):
            raise ConflictError("This courier has parcels in history. Set disponible=false instead.")
