import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models.concurso_model import Concurso

logger = logging.getLogger(__name__)


def criar_concurso(db: Session, dados: dict[str, object]) -> Concurso:
    concurso = Concurso(**dados)
    try:
        db.add(concurso)
        db.commit()
        db.refresh(concurso)
        return concurso
    except Exception:
        db.rollback()
        logger.exception("Erro ao criar concurso")
        raise


def buscar_todos_concursos(db: Session) -> list[Concurso]:
    try:
        return list(db.scalars(select(Concurso).order_by(Concurso.id_concurso)))
    except Exception:
        logger.exception("Erro ao consultar concursos")
        raise


def buscar_concurso(
    db: Session, codigo_procedimento: str
) -> Concurso | None:
    try:
        return db.scalar(
            select(Concurso).where(
                Concurso.codigo_procedimento == codigo_procedimento
            )
        )
    except Exception:
        logger.exception("Erro ao consultar concurso pelo código do procedimento")
        raise


def atualizar_concurso(
    db: Session, codigo_procedimento: str, dados: dict[str, object]
) -> Concurso | None:
    try:
        concurso = db.scalar(
            select(Concurso).where(
                Concurso.codigo_procedimento == codigo_procedimento
            )
        )
        if concurso is None:
            return None

        for campo, valor in dados.items():
            setattr(concurso, campo, valor)

        db.commit()
        db.refresh(concurso)
        return concurso
    except Exception:
        db.rollback()
        logger.exception("Erro ao atualizar concurso")
        raise


def eliminar_concurso(db: Session, codigo_procedimento: str) -> bool:
    try:
        concurso = db.scalar(
            select(Concurso).where(
                Concurso.codigo_procedimento == codigo_procedimento
            )
        )
        if concurso is None:
            return False

        db.delete(concurso)
        db.commit()
        return True
    except Exception:
        db.rollback()
        logger.exception("Erro ao eliminar concurso")
        raise
