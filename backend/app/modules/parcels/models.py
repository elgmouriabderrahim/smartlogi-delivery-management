from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Enum as SQLAlchemyEnum, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import PrioriteColis, StatutColis
from app.database.base import Base


class Colis(Base):
    __tablename__ = "colis"
    __table_args__ = (
        CheckConstraint("poids > 0", name="ck_colis_poids_positif"),
        CheckConstraint("statut <> 'LIVRE' OR preuve_livraison IS NOT NULL", name="ck_colis_preuve_livraison"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    numero_suivi: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    poids: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    prix_livraison: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    statut: Mapped[StatutColis] = mapped_column(
        SQLAlchemyEnum(
            StatutColis,
            values_callable=lambda enum: [item.value for item in enum],
            name="statut_colis",
            native_enum=False,
        ),
        default=StatutColis.CREE,
        nullable=False,
    )
    priorite: Mapped[PrioriteColis] = mapped_column(
        SQLAlchemyEnum(PrioriteColis, name="priorite_colis", native_enum=False),
        default=PrioriteColis.NORMALE,
        nullable=False,
        index=True,
    )
    ville_destination: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    preuve_livraison: Mapped[str | None] = mapped_column(String(500), nullable=True)
    date_creation: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    date_collecte: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    date_livraison: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    client_expediteur_id: Mapped[int] = mapped_column(
        ForeignKey("client_expediteur.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    destinataire_id: Mapped[int] = mapped_column(
        ForeignKey("destinataire.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreur.id", ondelete="RESTRICT"), nullable=True, index=True
    )
    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zone.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    client_expediteur = relationship("ClientExpediteur", back_populates="colis")
    destinataire = relationship("Destinataire", back_populates="colis")
    livreur = relationship("Livreur", back_populates="colis")
    zone = relationship("Zone", back_populates="colis")
    historiques = relationship(
        "HistoriqueLivraison",
        back_populates="colis",
        cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.id",
    )
