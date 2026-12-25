from typing import Any

from app.core.exceptions import ConflictError, NotFoundError
from app.core.service import CrudService
from app.modules.parcels.repository import ParcelRepository
from app.modules.recipients.models import Destinataire
from app.modules.zones.repository import ZoneRepository


class RecipientService(CrudService[Destinataire]):
    resource = "Recipient"

    def validate(self, values: dict[str, Any], entity: Destinataire | None) -> None:
        zone_id = values.get("zone_id")
        if zone_id is not None and ZoneRepository(self.db).get(zone_id) is None:
            raise NotFoundError(f"Zone {zone_id} not found.")

    def check_deletable(self, entity: Destinataire) -> None:
        if ParcelRepository(self.db).exists(destinataire_id=entity.id):
            raise ConflictError("This recipient has parcels and cannot be deleted.")
