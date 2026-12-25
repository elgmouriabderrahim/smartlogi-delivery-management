from app.modules.recipients.models import Destinataire
from app.modules.recipients.schemas import RecipientRead


def to_recipient_read(entity: Destinataire) -> RecipientRead:
    return RecipientRead.model_validate(entity, from_attributes=True)
