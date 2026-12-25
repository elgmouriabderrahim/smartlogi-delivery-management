from app.core.repository import BaseRepository
from app.modules.zones.models import Zone


class ZoneRepository(BaseRepository[Zone]):
    model = Zone
    search_fields = ("nom", "ville", "code_postal")
