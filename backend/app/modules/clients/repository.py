from app.core.repository import BaseRepository
from app.modules.clients.models import ClientExpediteur


class ClientRepository(BaseRepository[ClientExpediteur]):
    model = ClientExpediteur
    search_fields = ("nom", "prenom", "email", "telephone", "ville")
