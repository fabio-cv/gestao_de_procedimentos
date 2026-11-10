from datetime import date, datetime
from enum import Enum
from sqlalchemy import (
    DDL,
    Date,
    Enum as SQLAlchemyEnum,
    FetchedValue,
    String,
    TIMESTAMP,
    event,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..config.database import Base


class TipoProcedimento(str, Enum):
    CONCURSO_PUBLICO = "Concurso Público"
    CONCURSO_RESTRICTO = "Concurso Restrito"
    AJUSTE_DIRETO = "Ajuste Direto"


class Concurso(Base):
    __tablename__ = "concursos"

    id_concurso: Mapped[int] = mapped_column(
        primary_key=True, 
        autoincrement=True
    )
    
    codigo_procedimento: Mapped[str] = mapped_column(
        String(30), 
        nullable=False, 
        unique=True
    )
    
    titulo: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    
    tipo_procedimento: Mapped[TipoProcedimento] = mapped_column(
        SQLAlchemyEnum(
            TipoProcedimento,
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
            name="tipo_procedimento_enum",
        ),
        nullable=False,
    )
    
    data_publicacao: Mapped[date] = mapped_column(
        Date, 
        nullable=False
    )
    
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=func.current_timestamp()
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
        server_onupdate=FetchedValue(),
    )
    anexos: Mapped[list["Anexo"]] = relationship(
        back_populates="concurso",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    estados: Mapped[list["EstadoConcurso"]] = relationship(
        back_populates="concurso",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="EstadoConcurso.id_estado",
    )

    @property
    def estado_atual(self):
        return self.estados[-1].tipo_estado if self.estados else None


event.listen(
    Concurso.__table__,
    "after_create",
    DDL(
        "ALTER TABLE concursos MODIFY COLUMN updated_at TIMESTAMP NOT NULL "
        "DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
    ).execute_if(dialect="mysql"),
)
