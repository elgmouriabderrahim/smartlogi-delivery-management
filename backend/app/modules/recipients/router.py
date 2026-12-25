from typing import Literal

from fastapi import APIRouter, Depends, Response, status

from app.core.pagination import ListParams, to_page
from app.core.schemas import Page
from app.dependencies.services import get_recipient_service
from app.modules.recipients.mapper import to_recipient_read
from app.modules.recipients.models import Destinataire
from app.modules.recipients.schemas import RecipientCreate, RecipientRead, RecipientUpdate
from app.modules.recipients.service import RecipientService

router = APIRouter(prefix="/recipients", tags=["Recipients"])


@router.post("", response_model=RecipientRead, status_code=status.HTTP_201_CREATED)
def create_recipient(data: RecipientCreate, service: RecipientService = Depends(get_recipient_service)):
    return to_recipient_read(service.create(data))


@router.get("", response_model=Page[RecipientRead])
def list_recipients(
    ville: str | None = None,
    zone_id: int | None = None,
    sort_by: Literal["id", "nom", "prenom", "ville", "created_at"] = "id",
    params: ListParams = Depends(),
    service: RecipientService = Depends(get_recipient_service),
):
    filters = []
    if ville is not None:
        filters.append(Destinataire.ville == ville)
    if zone_id is not None:
        filters.append(Destinataire.zone_id == zone_id)
    items, total = service.list(params, sort_by, filters)
    return to_page(items, total, params, to_recipient_read)


@router.get("/{recipient_id}", response_model=RecipientRead)
def get_recipient(recipient_id: int, service: RecipientService = Depends(get_recipient_service)):
    return to_recipient_read(service.get(recipient_id))


@router.patch("/{recipient_id}", response_model=RecipientRead)
def update_recipient(recipient_id: int, data: RecipientUpdate, service: RecipientService = Depends(get_recipient_service)):
    return to_recipient_read(service.update(recipient_id, data))


@router.delete("/{recipient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipient(recipient_id: int, service: RecipientService = Depends(get_recipient_service)):
    service.delete(recipient_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
