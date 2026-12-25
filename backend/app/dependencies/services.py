from fastapi import Depends
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.modules.chatbot.llm_client import LLMClient
from app.modules.chatbot.service import ChatbotService
from app.modules.clients.repository import ClientRepository
from app.modules.clients.service import ClientService
from app.modules.couriers.repository import CourierRepository
from app.modules.couriers.service import CourierService
from app.modules.parcels.repository import ParcelRepository
from app.modules.parcels.service import ParcelService
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.service import RecipientService
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))


def get_client_service(db: Session = Depends(get_db)) -> ClientService:
    return ClientService(ClientRepository(db))


def get_recipient_service(db: Session = Depends(get_db)) -> RecipientService:
    return RecipientService(RecipientRepository(db))


def get_courier_service(db: Session = Depends(get_db)) -> CourierService:
    return CourierService(CourierRepository(db))


def get_parcel_service(db: Session = Depends(get_db)) -> ParcelService:
    return ParcelService(ParcelRepository(db))


def get_llm_client() -> LLMClient:
    return LLMClient()


def get_chatbot_service(
    parcels: ParcelService = Depends(get_parcel_service),
    llm: LLMClient = Depends(get_llm_client),
) -> ChatbotService:
    return ChatbotService(parcels, llm)
