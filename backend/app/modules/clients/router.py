from typing import Literal

from fastapi import APIRouter, Depends, Response, status

from app.core.pagination import ListParams, to_page
from app.core.schemas import Page
from app.dependencies.services import get_client_service, get_parcel_service
from app.modules.clients.mapper import to_client_read
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate
from app.modules.clients.service import ClientService
from app.modules.parcels.filters import ParcelSort
from app.modules.parcels.mapper import to_parcel_read
from app.modules.parcels.models import Colis
from app.modules.parcels.schemas import DeliveryRequest, ParcelCreate, ParcelRead
from app.modules.parcels.service import ParcelService

router = APIRouter(prefix="/clients", tags=["Sender clients"])


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
def create_client(data: ClientCreate, service: ClientService = Depends(get_client_service)):
    return to_client_read(service.create(data))


@router.get("", response_model=Page[ClientRead])
def list_clients(
    ville: str | None = None,
    sort_by: Literal["id", "nom", "prenom", "ville", "created_at"] = "id",
    params: ListParams = Depends(),
    service: ClientService = Depends(get_client_service),
):
    filters = []
    if ville is not None:
        filters.append(ClientExpediteur.ville == ville)
    items, total = service.list(params, sort_by, filters)
    return to_page(items, total, params, to_client_read)


@router.get("/{client_id}", response_model=ClientRead)
def get_client(client_id: int, service: ClientService = Depends(get_client_service)):
    return to_client_read(service.get(client_id))


@router.patch("/{client_id}", response_model=ClientRead)
def update_client(client_id: int, data: ClientUpdate, service: ClientService = Depends(get_client_service)):
    return to_client_read(service.update(client_id, data))


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: int, service: ClientService = Depends(get_client_service)):
    service.delete(client_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{client_id}/parcels", response_model=ParcelRead, status_code=status.HTTP_201_CREATED)
def request_delivery(
    client_id: int,
    data: DeliveryRequest,
    parcels: ParcelService = Depends(get_parcel_service),
):
    request = ParcelCreate(**data.model_dump(), client_expediteur_id=client_id)
    return to_parcel_read(parcels.create(request))


@router.get("/{client_id}/parcels", response_model=Page[ParcelRead])
def list_client_parcels(
    client_id: int,
    sort_by: ParcelSort = "id",
    params: ListParams = Depends(),
    clients: ClientService = Depends(get_client_service),
    parcels: ParcelService = Depends(get_parcel_service),
):
    clients.get(client_id)
    items, total = parcels.list(params, sort_by, [Colis.client_expediteur_id == client_id])
    return to_page(items, total, params, to_parcel_read)
