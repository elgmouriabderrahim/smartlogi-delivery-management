from app.core.repository import BaseRepository
from app.modules.couriers.models import Livreur


class CourierRepository(BaseRepository[Livreur]):
    model = Livreur
    search_fields = ("nom", "prenom", "telephone", "vehicule")
