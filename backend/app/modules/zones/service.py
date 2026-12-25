from app.core.exceptions import ConflictError
from app.core.service import CrudService
from app.modules.couriers.repository import CourierRepository
from app.modules.parcels.repository import ParcelRepository
from app.modules.recipients.repository import RecipientRepository
from app.modules.zones.models import Zone


class ZoneService(CrudService[Zone]):
    resource = "Zone"

    def check_deletable(self, entity: Zone) -> None:
        for repository in (CourierRepository, ParcelRepository, RecipientRepository):
            if repository(self.db).exists(zone_id=entity.id):
                raise ConflictError("This zone is still in use. Set active=false instead.")
