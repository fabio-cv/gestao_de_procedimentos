from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.orm import Session

from ..config.database import get_db
from ..controllers import concurso_controller, estado_concurso_controller
from ..models.concurso_model import TipoProcedimento
from ..models.estado_concurso_model import TipoEstado
from ..utils.validador_anexos import validar_caminho_anexo

router = APIRouter(tags=["Concursos"])


class AnexoCreate(BaseModel):
    nome_anexo: str = Field(min_length=1, max_length=100)
    caminho_anexo: str = Field(min_length=1, max_length=255)

    @field_validator("caminho_anexo")
    @classmethod
    def validar_caminho(cls, valor: str) -> str:
        return validar_caminho_anexo(valor)


class AnexoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    nome_anexo: str
    caminho_anexo: str


class ConcursoCreate(BaseModel):
    codigo_procedimento: str | None = Field(default=None, min_length=1, max_length=30)
    titulo: str = Field(min_length=1, max_length=255)
    tipo_procedimento: TipoProcedimento
    data_publicacao: date
    anexos: list[AnexoCreate] = Field(default_factory=list)


class ConcursoUpdate(BaseModel):
    titulo: str = Field(min_length=1, max_length=255)
    tipo_procedimento: TipoProcedimento
    data_publicacao: date


class ConcursoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_concurso: int
    codigo_procedimento: str
    titulo: str
    tipo_procedimento: TipoProcedimento
    data_publicacao: date
    estado_atual: TipoEstado | None
    anexos: list[AnexoRead] = Field(default_factory=list)


class ConcursoPorEstadoRead(BaseModel):
    codigo_procedimento: str
    titulo: str
    tipo_procedimento: TipoProcedimento
    data_publicacao: date
    tipo_estado: TipoEstado
    data_ato_publico: datetime | None


class ProcedureSummary(BaseModel):
    inicial: int
    atoPublico: int
    analisePropostas: int
    adjudicacao: int


class ConcursoPage(BaseModel):
    items: list[ConcursoRead]
    total: int
    limit: int
    offset: int
    has_next: bool
    next_offset: int | None


@router.post("/concursos",
             status_code=201,
             response_model=ConcursoRead
            )
def criar_concurso(dados: ConcursoCreate, db: Session = Depends(get_db)):
    try:
        return concurso_controller.criar_concurso(db, dados.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get(
    "/concursos/estado",
    response_model=list[ConcursoPorEstadoRead],
)
def buscar_concursos_por_estado(
    tipo_estado: TipoEstado, db: Session = Depends(get_db)
):
    return estado_concurso_controller.buscar_concursos_por_estado(db, tipo_estado)


# contar concursos por estado
@router.get("/concursos/estados/count", response_model=ProcedureSummary)
def contar_concursos_por_estado(db: Session = Depends(get_db)):
    return estado_concurso_controller.contar_concursos_por_estado(db)


@router.get("/concursos/{codigo_procedimento}", response_model=ConcursoRead)
def buscar_concurso(codigo_procedimento: str, db: Session = Depends(get_db)):
    concurso = concurso_controller.buscar_concurso(db, codigo_procedimento)
    if concurso is None:
        raise HTTPException(
            status_code=404, 
            detail="Concurso não encontrado"
        )
    return concurso


@router.get("/concursos", response_model=ConcursoPage)
def buscar_todos_concursos(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    return concurso_controller.buscar_todos_concursos(db, limit, offset)


@router.put(
    "/concursos/{codigo_procedimento}", response_model=ConcursoRead)
def atualizar_concurso(
    codigo_procedimento: str,
    dados: ConcursoUpdate,
    db: Session = Depends(get_db),
):
    concurso = concurso_controller.atualizar_concurso(
        db, codigo_procedimento, dados.model_dump()
    )
    if concurso is None:
        raise HTTPException(
            status_code=404,
            detail="Concurso não encontrado"
        )
    return concurso


@router.delete("/concursos/{codigo_procedimento}", status_code=204)
def eliminar_concurso(codigo_procedimento: str, db: Session = Depends(get_db)):
    if not concurso_controller.eliminar_concurso(db, codigo_procedimento):
        raise HTTPException(
            status_code=404,
            detail="Concurso não encontrado"
        )
