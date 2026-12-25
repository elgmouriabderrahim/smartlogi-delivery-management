from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneRead


def to_zone_read(entity: Zone) -> ZoneRead:
    return ZoneRead.model_validate(entity, from_attributes=True)
