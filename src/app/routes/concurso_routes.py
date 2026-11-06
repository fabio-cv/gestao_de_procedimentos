from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..config.database import get_db
from ..controllers.concurso_controller import create, delete, get_all_concursos, update

router = APIRouter()


class ConcursoCreate(BaseModel):
    codigo_procedimento: str
    titulo: str
    tipo_procedimento: str
    data_publicacao: date


class ConcursoUpdate(BaseModel):
    codigo_procedimento: str
    titulo: str
    tipo_procedimento: str
    data_publicacao: date


@router.get("/concursos")
def get_concursos(db: Session = Depends(get_db)):
    return get_all_concursos(db)


@router.post("/concursos", status_code=201)
def criar_concurso(dados: ConcursoCreate, db: Session = Depends(get_db)):
    return create(db, dados.model_dump())


@router.put("/concursos/{codigo_procedimento}")
def atualizar_concurso(
    codigo_procedimento: str,
    dados: ConcursoUpdate,
    db: Session = Depends(get_db),
):
    concurso = update(db, codigo_procedimento, dados.model_dump())
    if concurso is None:
        raise HTTPException(status_code=404, detail="Concurso não encontrado")
    return concurso


@router.delete("/concursos/{codigo_procedimento}", status_code=204)
def eliminar_concurso(codigo_procedimento: str, db: Session = Depends(get_db)):
    if not delete(db, codigo_procedimento):
        raise HTTPException(status_code=404, detail="Concurso não encontrado")
