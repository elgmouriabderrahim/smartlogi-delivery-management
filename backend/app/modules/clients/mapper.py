from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientRead


def to_client_read(entity: ClientExpediteur) -> ClientRead:
    return ClientRead.model_validate(entity, from_attributes=True)
