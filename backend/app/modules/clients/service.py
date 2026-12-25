from typing import Any

from app.core.exceptions import ConflictError
from app.core.service import CrudService
from app.modules.clients.models import ClientExpediteur
from app.modules.parcels.repository import ParcelRepository


class ClientService(CrudService[ClientExpediteur]):
    resource = "Sender client"

    def validate(self, values: dict[str, Any], entity: ClientExpediteur | None) -> None:
        email = values.get("email")
        if email and (entity is None or email != entity.email) and self.repository.exists(email=email):
            raise ConflictError("A client with this email already exists.")

    def check_deletable(self, entity: ClientExpediteur) -> None:
        if ParcelRepository(self.db).exists(client_expediteur_id=entity.id):
            raise ConflictError("This client has parcels and cannot be deleted.")
