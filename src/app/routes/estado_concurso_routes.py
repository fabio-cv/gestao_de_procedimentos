from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from ..config.database import get_db
from ..controllers import estado_concurso_controller
from ..models.concurso_model import TipoProcedimento
from ..models.estado_concurso_model import TipoEstado

router = APIRouter(tags=["Estados dos Concursos"])


class EstadoConcursoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_estado: int
    codigo_procedimento: str
    titulo: str
    tipo_estado: TipoEstado
    data_ato_publico: datetime | None


class EstadoConcursoCreate(BaseModel):
    id_concurso: int
    tipo_estado: TipoEstado
    data_ato_publico: datetime


class ConcursoPorEstadoRead(BaseModel):
    codigo_procedimento: str
    titulo: str
    tipo_procedimento: TipoProcedimento
    data_publicacao: date
    tipo_estado: TipoEstado
    data_ato_publico: datetime | None


@router.post(
    "/estado_concursos",
    status_code=201,
    response_model=EstadoConcursoRead,
)
def criar_estado_concurso(
    dados: EstadoConcursoCreate, db: Session = Depends(get_db)
):
    estado = estado_concurso_controller.criar_estado_concurso(
        db,
        dados.id_concurso,
        dados.tipo_estado,
        dados.data_ato_publico,
    )
    if estado is None:
        raise HTTPException(status_code=404, detail="Concurso não encontrado")
    return estado


@router.get("/estado_concursos/{id_concurso}", response_model=EstadoConcursoRead)
def buscar_estado_concurso(id_concurso: int, db: Session = Depends(get_db)):
    estado = estado_concurso_controller.buscar_estado_concurso(db, id_concurso)
    if estado is None:
        raise HTTPException(
            status_code=404,
            detail="Estado do concurso não encontrado"
        )
    return estado


@router.get("/estado_concursos", response_model=list[EstadoConcursoRead])
def buscar_todos_estados_concursos(db: Session = Depends(get_db)):
    return estado_concurso_controller.buscar_todos_estados_concursos(db)


@router.get(
    "/concursos/estado",
    response_model=list[ConcursoPorEstadoRead],
)
def buscar_concursos_por_estado(
    tipo_estado: TipoEstado, db: Session = Depends(get_db)
):
    return estado_concurso_controller.buscar_concursos_por_estado(db, tipo_estado)


@router.get(
    "/estado_concursos/{id_concurso}/historico",
    response_model=list[EstadoConcursoRead],
)
def buscar_historico_estados_concurso(
    id_concurso: int, db: Session = Depends(get_db)
):
    return estado_concurso_controller.buscar_historico_estados_concurso(
        db, id_concurso
    )
