from datetime import datetime
from enum import Enum

from sqlalchemy import (
    DDL,
    DateTime,
    Enum as SQLAlchemyEnum,
    FetchedValue,
    ForeignKey,
    TIMESTAMP,
    UniqueConstraint,
    event,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..config.database import Base


class TipoEstado(str, Enum):
    INICIAL = "Inicial"
    ATO_PUBLICO = "Ato Público"
    ANALISE_PROPOSTAS = "Análise de Propostas"
    ADJUDICACAO = "Adjudicação"


class EstadoConcurso(Base):
    __tablename__ = "estado_concursos"
    __table_args__ = (
        UniqueConstraint(
            "id_concurso", "tipo_estado", name="uq_estado_concurso_tipo"
        ),
    )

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
        TIMESTAMP, nullable=False, server_default=func.current_timestamp()
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        server_onupdate=FetchedValue(),
    )
    concurso: Mapped["Concurso"] = relationship(back_populates="estados")
    anexos: Mapped[list["Anexo"]] = relationship(
        back_populates="estado", passive_deletes=True
    )


event.listen(
    EstadoConcurso.__table__,
    "after_create",
    DDL(
        "ALTER TABLE estado_concursos MODIFY COLUMN updated_at TIMESTAMP NOT NULL "
        "DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
    ).execute_if(dialect="mysql"),
)
