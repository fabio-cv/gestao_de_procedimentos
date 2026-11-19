import logging

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models.anexo_model import Anexo
from ..models.concurso_model import Concurso
from ..models.estado_concurso_model import EstadoConcurso, TipoEstado
from ..utils.codigo_proc_padrao import padronizar_codigo_procedimento

logger = logging.getLogger(__name__)


def criar_concurso(db: Session, dados: dict[str, object]) -> Concurso:
    anexos = dados.pop("anexos", [])
    tipo_procedimento = dados["tipo_procedimento"]
    codigo_procedimento = dados.get("codigo_procedimento")
    codigo_informado = bool(codigo_procedimento)
    if not codigo_informado:
        codigo_procedimento = padronizar_codigo_procedimento(tipo_procedimento)
    prefixo = codigo_procedimento.rsplit("-", 1)[0]
    codigos_usados = {
        codigo
        for (codigo,) in db.execute(
            select(Concurso.codigo_procedimento).where(
                Concurso.codigo_procedimento.like(f"{prefixo}-%")
            )
        )
    }
    if len(codigos_usados) >= 999:
        raise ValueError("NÃ£o hÃ¡ cÃ³digos disponÃ­veis para este tipo e ano.")

    if codigo_informado and codigo_procedimento in codigos_usados:
        raise ValueError("J\u00e1 existe um concurso com este c\u00f3digo de procedimento.")
    while codigo_procedimento in codigos_usados:
        codigo_procedimento = padronizar_codigo_procedimento(tipo_procedimento)
    dados["codigo_procedimento"] = codigo_procedimento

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


def buscar_todos_concursos(
    db: Session, limit: int = 100, offset: int = 0
) -> list[Concurso]:
    try:
        consulta = (
            select(Concurso)
            .options(selectinload(Concurso.estados))
            .order_by(Concurso.data_publicacao.desc(), Concurso.id_concurso.desc())
            .limit(limit)
            .offset(offset)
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
        logger.exception("Erro ao consultar concurso pelo cÃ³digo do procedimento")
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
