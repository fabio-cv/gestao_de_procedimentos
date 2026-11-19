from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy.orm import Session

from ..config.database import get_db
from ..controllers import estado_concurso_controller
from ..controllers.estado_concurso_controller import EstadoConcursoDuplicadoError
from ..models.estado_concurso_model import TipoEstado
from ..utils.validador_anexos import validar_caminho_anexo

router = APIRouter(tags=["Estados dos Concursos"])


class AnexoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    nome_anexo: str
    caminho_anexo: str


class EstadoConcursoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_estado: int
    codigo_procedimento: str
    titulo: str
    tipo_estado: TipoEstado
    data_ato_publico: datetime | None
    anexos: list[AnexoRead] = Field(default_factory=list)


class AnexoCreate(BaseModel):
    nome_anexo: str = Field(min_length=1, max_length=100)
    caminho_anexo: str = Field(min_length=1, max_length=255)

    @field_validator("caminho_anexo")
    @classmethod
    def validar_caminho(cls, valor: str) -> str:
        return validar_caminho_anexo(valor)


class EstadoConcursoCreate(BaseModel):
    id_concurso: int
    tipo_estado: TipoEstado
    data_ato_publico: datetime | None = None
    anexos: list[AnexoCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validar_data_ato_publico(self):
        if self.tipo_estado == TipoEstado.ATO_PUBLICO and self.data_ato_publico is None:
            raise ValueError("data_ato_publico é obrigatória para o estado Ato Público")
        if self.tipo_estado != TipoEstado.ATO_PUBLICO and self.data_ato_publico is not None:
            raise ValueError("data_ato_publico só se aplica ao estado Ato Público")
        return self


class EstadoConcursoUpdate(BaseModel):
    anexos: list[AnexoCreate] = Field(min_length=1)


@router.post(
    "/estado_concursos",
    status_code=201,
    response_model=EstadoConcursoRead,
)
def adicionar_estado_ao_concurso(
    dados: EstadoConcursoCreate, db: Session = Depends(get_db)
):
    try:
        estado = estado_concurso_controller.criar_estado_concurso(
            db,
            dados.id_concurso,
            dados.tipo_estado,
            dados.data_ato_publico,
            [anexo.model_dump() for anexo in dados.anexos],
        )
    except EstadoConcursoDuplicadoError:
        raise HTTPException(
            status_code=409,
            detail="Este concurso já possui um registo para esse estado",
        )
    if estado is None:
        raise HTTPException(status_code=404, detail="Concurso não encontrado")
    return estado


@router.put(
    "/estado_concursos/{id_estado}",
    response_model=EstadoConcursoRead,
)
def atualizar_estado_concurso(
    id_estado: int,
    dados: EstadoConcursoUpdate,
    db: Session = Depends(get_db),
):
    estado = estado_concurso_controller.atualizar_estado_concurso(
        db,
        id_estado,
        [anexo.model_dump() for anexo in dados.anexos],
    )
    if estado is None:
        raise HTTPException(status_code=404, detail="Estado do concurso não encontrado")
    return estado


@router.get("/estado_concursos/{id_concurso}", response_model=EstadoConcursoRead)
def buscar_estado_concurso(id_concurso: int, db: Session = Depends(get_db)):
    estado, concurso_existe = estado_concurso_controller.buscar_estado_concurso(
        db, id_concurso
    )
    if not concurso_existe:
        raise HTTPException(status_code=404, detail="Concurso não encontrado")
    if estado is None:
        raise HTTPException(
            status_code=404,
            detail="O concurso existe, mas ainda não tem estados registados",
        )
    return estado


@router.get("/estado_concursos", response_model=list[EstadoConcursoRead])
def buscar_todos_estados_concursos(db: Session = Depends(get_db)):
    return estado_concurso_controller.buscar_todos_estados_concursos(db)


@router.get(
    "/estado_concursos/{id_concurso}/historico",
    response_model=list[EstadoConcursoRead],
)
def buscar_historico_estados_concurso(
    id_concurso: int, db: Session = Depends(get_db)
):
    historico = estado_concurso_controller.buscar_historico_estados_concurso(
        db, id_concurso
    )
    if historico is None:
        raise HTTPException(status_code=404, detail="Concurso não encontrado")
    return historico
