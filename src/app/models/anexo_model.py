from datetime import datetime

from sqlalchemy import (
    DDL,
    ForeignKey,
    FetchedValue,
    String,
    TIMESTAMP,
    event,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..config.database import Base


class Anexo(Base):
    __tablename__ = "anexos"

    id_anexo: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id_concurso: Mapped[int] = mapped_column(
        ForeignKey("concursos.id_concurso", ondelete="CASCADE"), nullable=False
    )
    id_estado: Mapped[int | None] = mapped_column(
        ForeignKey("estado_concursos.id_estado", ondelete="SET NULL"),
        nullable=True,
    )
    nome_anexo: Mapped[str] = mapped_column(String(100), nullable=False)
    caminho_anexo: Mapped[str] = mapped_column(String(255), nullable=False)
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
    concurso: Mapped["Concurso"] = relationship(back_populates="anexos")
    estado: Mapped["EstadoConcurso | None"] = relationship(back_populates="anexos")


event.listen(
    Anexo.__table__,
    "after_create",
    DDL(
        "ALTER TABLE anexos MODIFY COLUMN updated_at TIMESTAMP NOT NULL "
        "DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
    ).execute_if(dialect="mysql"),
)
