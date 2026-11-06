from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Enum as SQLAlchemyEnum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from ..config.database import Base


class TipoEstado(str, Enum):
    INICIAL = "Inicial"
    ATO_PUBLICO = "Ato Público"
    ANALISE_PROPOSTAS = "Análise de Propostas"
    ADJUDICACAO = "Adjudicação"


class EstadoConcurso(Base):
    __tablename__ = "estado_concursos"

    id_estado: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id_concurso: Mapped[int] = mapped_column(
        ForeignKey("concursos.id_concurso", ondelete="CASCADE"), nullable=False
    )
    tipo_estado: Mapped[TipoEstado] = mapped_column(
        SQLAlchemyEnum(
            TipoEstado,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
            name="tipo_estado_enum",
        ),
        nullable=False,
    )
    data_ato_publico: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )
