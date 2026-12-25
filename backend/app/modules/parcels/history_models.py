from datetime import datetime

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import StatutColis
from app.database.base import Base


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraison"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    colis_id: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ancien_statut: Mapped[StatutColis | None] = mapped_column(
        SQLAlchemyEnum(
            StatutColis,
            values_callable=lambda enum: [item.value for item in enum],
            name="statut_colis",
            native_enum=False,
        ),
        nullable=True,
    )
    nouveau_statut: Mapped[StatutColis] = mapped_column(
        SQLAlchemyEnum(
            StatutColis,
            values_callable=lambda enum: [item.value for item in enum],
            name="statut_colis",
            native_enum=False,
        ),
        nullable=False,
    )
    commentaire: Mapped[str | None] = mapped_column(String(500), nullable=True)
    localisation: Mapped[str | None] = mapped_column(String(255), nullable=True)
    date_changement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    colis = relationship("Colis", back_populates="historiques")
