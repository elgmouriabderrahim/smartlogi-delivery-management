from app.modules.couriers.models import Livreur
from app.modules.couriers.schemas import CourierRead


def to_courier_read(entity: Livreur) -> CourierRead:
    return CourierRead.model_validate(entity, from_attributes=True)
