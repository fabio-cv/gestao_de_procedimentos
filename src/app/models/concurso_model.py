from datetime import date, datetime
from enum import Enum
from sqlalchemy import Date, DateTime, Enum as SQLAlchemyEnum, String, func
from sqlalchemy.orm import Mapped, mapped_column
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
        DateTime, 
        nullable=False,
        server_default=func.current_timestamp()
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
        onupdate=func.current_timestamp(),
    )
