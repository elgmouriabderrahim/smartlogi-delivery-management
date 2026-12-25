from app.core.repository import BaseRepository
from app.modules.recipients.models import Destinataire


class RecipientRepository(BaseRepository[Destinataire]):
    model = Destinataire
    search_fields = ("nom", "prenom", "email", "telephone", "ville")
