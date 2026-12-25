from typing import Literal

from fastapi import APIRouter, Depends, Response, status

from app.core.pagination import ListParams, to_page
from app.core.schemas import Page
from app.dependencies.services import get_courier_service, get_parcel_service
from app.modules.couriers.mapper import to_courier_read
from app.modules.couriers.models import Livreur
from app.modules.couriers.schemas import CourierCreate, CourierRead, CourierUpdate
from app.modules.couriers.service import CourierService
from app.modules.parcels.filters import ParcelSort
from app.modules.parcels.mapper import to_parcel_read
from app.modules.parcels.models import Colis
from app.modules.parcels.schemas import ParcelRead, StatusChange
from app.modules.parcels.service import ParcelService

router = APIRouter(prefix="/couriers", tags=["Couriers"])


@router.post("", response_model=CourierRead, status_code=status.HTTP_201_CREATED)
def create_courier(data: CourierCreate, service: CourierService = Depends(get_courier_service)):
    return to_courier_read(service.create(data))


@router.get("", response_model=Page[CourierRead])
def list_couriers(
    zone_id: int | None = None,
    disponible: bool | None = None,
    sort_by: Literal["id", "nom", "prenom", "created_at"] = "id",
    params: ListParams = Depends(),
    service: CourierService = Depends(get_courier_service),
):
    filters = []
    if zone_id is not None:
        filters.append(Livreur.zone_id == zone_id)
    if disponible is not None:
        filters.append(Livreur.disponible == disponible)
    items, total = service.list(params, sort_by, filters)
    return to_page(items, total, params, to_courier_read)


@router.get("/{courier_id}", response_model=CourierRead)
def get_courier(courier_id: int, service: CourierService = Depends(get_courier_service)):
    return to_courier_read(service.get(courier_id))


@router.patch("/{courier_id}", response_model=CourierRead)
def update_courier(courier_id: int, data: CourierUpdate, service: CourierService = Depends(get_courier_service)):
    return to_courier_read(service.update(courier_id, data))


@router.delete("/{courier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_courier(courier_id: int, service: CourierService = Depends(get_courier_service)):
    service.delete(courier_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{courier_id}/parcels", response_model=Page[ParcelRead])
def list_assigned_parcels(
    courier_id: int,
    sort_by: ParcelSort = "id",
    params: ListParams = Depends(),
    couriers: CourierService = Depends(get_courier_service),
    parcels: ParcelService = Depends(get_parcel_service),
):
    couriers.get(courier_id)
    items, total = parcels.list(params, sort_by, [Colis.livreur_id == courier_id])
    return to_page(items, total, params, to_parcel_read)


@router.patch("/{courier_id}/parcels/{parcel_id}/status", response_model=ParcelRead)
def update_assigned_parcel_status(
    courier_id: int,
    parcel_id: int,
    data: StatusChange,
    parcels: ParcelService = Depends(get_parcel_service),
):
    return to_parcel_read(parcels.change_status(parcel_id, data, courier_id=courier_id))
