import logging

from sqlalchemy import MetaData, Table, delete as sql_delete, insert, text, update as sql_update
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

def create(db: Session, dados: dict[str, object]):
    try:
        concursos = Table("concursos", MetaData(), autoload_with=db.get_bind())
        result = db.execute(insert(concursos).values(**dados))
        db.commit()
        return {"primary_key": list(result.inserted_primary_key)}
    except Exception:
        db.rollback()
        logger.exception("Erro ao criar concurso")
        raise


def get_all_concursos(db: Session):
    try:
        result = db.execute(text("SELECT * FROM concursos"))
        return [dict(row) for row in result.mappings()]
    except Exception:
        logger.exception("Erro ao consultar concursos")
        raise


def update(db: Session, codigo_procedimento: str, dados: dict[str, object]):
    try:
        concursos = Table("concursos", MetaData(), autoload_with=db.get_bind())
        result = db.execute(
            sql_update(concursos)
            .where(concursos.c.codigo_procedimento == codigo_procedimento)
            .values(**dados)
        )
        if result.rowcount == 0:
            db.rollback()
            return None
        db.commit()
        return {"message": "Concurso atualizado com sucesso"}
    except Exception:
        db.rollback()
        logger.exception("Erro ao atualizar concurso")
        raise


def delete(db: Session, codigo_procedimento: str):
    try:
        concursos = Table("concursos", MetaData(), autoload_with=db.get_bind())
        result = db.execute(
            sql_delete(concursos).where(
                concursos.c.codigo_procedimento == codigo_procedimento
            )
        )
        if result.rowcount == 0:
            db.rollback()
            return False
        db.commit()
        return True
    except Exception:
        db.rollback()
        logger.exception("Erro ao eliminar concurso")
        raise



