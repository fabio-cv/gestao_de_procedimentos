import logging

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models.anexo_model import Anexo
from ..models.concurso_model import Concurso
from ..models.estado_concurso_model import EstadoConcurso, TipoEstado

logger = logging.getLogger(__name__)


def criar_concurso(db: Session, dados: dict[str, object]) -> Concurso:
    anexos = dados.pop("anexos", [])
    concurso = Concurso(**dados)
    try:
        db.add(concurso)
        db.flush()
        estado_inicial = EstadoConcurso(
            tipo_estado=TipoEstado.INICIAL,
            data_ato_publico=None,
        )
        concurso.estados.append(estado_inicial)
        db.flush()
        estado_inicial.anexos.extend(
            Anexo(id_concurso=concurso.id_concurso, **anexo)
            for anexo in anexos
        )
        db.commit()
        db.refresh(concurso)
        return concurso
    except Exception:
        db.rollback()
        logger.exception("Erro ao criar concurso")
        raise


def buscar_todos_concursos(db: Session) -> list[Concurso]:
    try:
        consulta = (
            select(Concurso)
            .options(selectinload(Concurso.estados))
            .order_by(Concurso.id_concurso)
        )
        return list(db.scalars(consulta))
    except Exception:
        logger.exception("Erro ao consultar concursos")
        raise


def buscar_concurso(
    db: Session, codigo_procedimento: str
) -> Concurso | None:
    try:
        return db.scalar(
            select(Concurso)
            .options(selectinload(Concurso.estados))
            .where(Concurso.codigo_procedimento == codigo_procedimento)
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
