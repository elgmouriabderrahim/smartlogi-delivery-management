from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from app.core.enums import PrioriteColis, StatutColis
from app.core.schemas import InputSchema, Name, UpdateSchema

Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
Comment = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
Location = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)]
Proof = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
Weight = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]
Price = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]


class DeliveryRequest(InputSchema):
    """Delivery request made by a sender client (no price, the server computes it)."""

    description: Description
    poids: Weight
    priorite: PrioriteColis = PrioriteColis.NORMALE
    destinataire_id: int
    ville_destination: Name | None = Field(None, description="Defaults to the recipient's city")
    zone_id: int | None = Field(None, description="Defaults to the recipient's zone")


class ParcelCreate(DeliveryRequest):
    client_expediteur_id: int
    prix_livraison: Price | None = Field(None, description="Computed when omitted")


class ParcelUpdate(UpdateSchema):
    description: Description | None = None
    poids: Weight | None = None
    priorite: PrioriteColis | None = None
    ville_destination: Name | None = None
    zone_id: int | None = None
    prix_livraison: Price | None = None


class AssignCourier(InputSchema):
    livreur_id: int


class StatusChange(InputSchema):
    statut: StatutColis
    commentaire: Comment | None = None
    localisation: Location | None = None
    preuve_livraison: Proof | None = Field(
        None, description="Required for LIVRE: signature reference, photo URL or code"
    )


class ParcelRead(BaseModel):
    id: int
    numero_suivi: str
    description: str
    poids: Decimal
    prix_livraison: Decimal
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    preuve_livraison: str | None
    date_creation: datetime
    date_collecte: datetime | None
    date_livraison: datetime | None
    updated_at: datetime
    client_expediteur_id: int
    destinataire_id: int
    livreur_id: int | None
    zone_id: int


class HistoryRead(BaseModel):
    id: int
    colis_id: int
    ancien_statut: StatutColis | None
    nouveau_statut: StatutColis
    commentaire: str | None
    localisation: str | None
    date_changement: datetime


class TrackingEvent(BaseModel):
    statut: StatutColis
    date_changement: datetime


class TrackingRead(BaseModel):
    """Public view: no names, phone numbers, addresses, comments or proof."""

    numero_suivi: str
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    date_livraison: datetime | None
    historique: list[TrackingEvent]
