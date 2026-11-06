import logging
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models.concurso_model import Concurso
from ..models.estado_concurso_model import EstadoConcurso, TipoEstado

logger = logging.getLogger(__name__)


def _estado_com_concurso(
    estado: EstadoConcurso, codigo_procedimento: str, titulo: str
) -> dict[str, object]:
    return {
        "id_estado": estado.id_estado,
        "codigo_procedimento": codigo_procedimento,
        "titulo": titulo,
        "tipo_estado": estado.tipo_estado,
        "data_ato_publico": estado.data_ato_publico,
        "created_at": estado.created_at,
        "updated_at": estado.updated_at,
    }


def criar_estado_concurso(
    db: Session,
    id_concurso: int,
    tipo_estado: TipoEstado,
    data_ato_publico: datetime,
) -> dict[str, object] | None:
    try:
        concurso = db.get(Concurso, id_concurso)
        if concurso is None:
            return None

        estado = EstadoConcurso(
            id_concurso=id_concurso,
            tipo_estado=tipo_estado,
            data_ato_publico=data_ato_publico,
        )
        db.add(estado)
        db.commit()
        db.refresh(estado)
        return _estado_com_concurso(
            estado, concurso.codigo_procedimento, concurso.titulo
        )
    except Exception:
        db.rollback()
        logger.exception("Erro ao criar estado do concurso")
        raise


def buscar_estado_concurso(db: Session, id_concurso: int) -> dict[str, object] | None:
    try:
        resultado = db.execute(
            select(EstadoConcurso, Concurso.codigo_procedimento, Concurso.titulo)
            .join(Concurso, Concurso.id_concurso == EstadoConcurso.id_concurso)
            .where(EstadoConcurso.id_concurso == id_concurso)
            .order_by(EstadoConcurso.id_estado.desc())
            .limit(1)
        ).first()
        if resultado is None:
            return None
        estado, codigo_procedimento, titulo = resultado
        return _estado_com_concurso(estado, codigo_procedimento, titulo)
    except Exception:
        logger.exception("Erro ao consultar estado do concurso")
        raise


def buscar_historico_estados_concurso(
    db: Session, id_concurso: int
) -> list[dict[str, object]]:
    try:
        resultados = db.execute(
            select(EstadoConcurso, Concurso.codigo_procedimento, Concurso.titulo)
            .join(Concurso, Concurso.id_concurso == EstadoConcurso.id_concurso)
            .where(EstadoConcurso.id_concurso == id_concurso)
            .order_by(EstadoConcurso.id_estado)
        )
        return [
            _estado_com_concurso(estado, codigo_procedimento, titulo)
            for estado, codigo_procedimento, titulo in resultados
        ]
    except Exception:
        logger.exception("Erro ao consultar histórico de estados do concurso")
        raise


def buscar_concursos_por_estado(
    db: Session, tipo_estado: TipoEstado
) -> list[dict[str, object]]:
    try:
        ultimo_estado = (
            select(
                EstadoConcurso.id_concurso,
                func.max(EstadoConcurso.id_estado).label("id_estado"),
            )
            .group_by(EstadoConcurso.id_concurso)
            .subquery()
        )
        resultados = db.execute(
            select(Concurso, EstadoConcurso)
            .join(
                ultimo_estado,
                ultimo_estado.c.id_concurso == Concurso.id_concurso,
            )
            .join(
                EstadoConcurso,
                EstadoConcurso.id_estado == ultimo_estado.c.id_estado,
            )
            .where(EstadoConcurso.tipo_estado == tipo_estado)
            .order_by(Concurso.id_concurso)
        )
        return [
            {
                "codigo_procedimento": concurso.codigo_procedimento,
                "titulo": concurso.titulo,
                "tipo_procedimento": concurso.tipo_procedimento,
                "data_publicacao": concurso.data_publicacao,
                "tipo_estado": estado.tipo_estado,
                "data_ato_publico": estado.data_ato_publico,
            }
            for concurso, estado in resultados
        ]
    except Exception:
        logger.exception("Erro ao consultar concursos pelo estado atual")
        raise


def buscar_todos_estados_concursos(db: Session) -> list[dict[str, object]]:
    try:
        resultados = db.execute(
            select(EstadoConcurso, Concurso.codigo_procedimento, Concurso.titulo)
            .join(Concurso, Concurso.id_concurso == EstadoConcurso.id_concurso)
            .order_by(EstadoConcurso.id_estado)
        )
        return [
            _estado_com_concurso(estado, codigo_procedimento, titulo)
            for estado, codigo_procedimento, titulo in resultados
        ]
    except Exception:
        logger.exception("Erro ao consultar estados dos concursos")
        raise
