import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError, IntegrityError

from .config.settings import settings
from .config.database import Base, engine
from .routes.concurso_routes import router as concurso_router
from .routes.estado_concurso_routes import router as estado_concurso_router
from fastapi.middleware.cors import CORSMiddleware


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    debug=settings.debug,
    swagger_ui_parameters={"operationsSorter": "method"}
)


origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _erro_integridade(exc: IntegrityError | DataError) -> JSONResponse:
    origem = exc.orig
    argumentos = getattr(origem, "args", ())
    codigo = argumentos[0] if argumentos and isinstance(argumentos[0], int) else None
    mensagem = str(origem).lower()

    if codigo == 1062 or "duplicate entry" in mensagem or "unique constraint failed" in mensagem:
        return JSONResponse(
            status_code=409,
            content={"detail": "Já existe um registo com um valor único informado."},
        )

    if codigo in (1451, 1452) or "foreign key constraint failed" in mensagem:
        return JSONResponse(
            status_code=422,
            content={"detail": "A referência informada não existe ou não pode ser usada."},
        )

    if codigo == 1406 or "data too long" in mensagem:
        return JSONResponse(
            status_code=422,
            content={"detail": "Um dos valores excede o tamanho permitido pela coluna."},
        )

    if isinstance(exc, DataError):
        return JSONResponse(
            status_code=422,
            content={"detail": "Os dados enviados não são válidos para a base de dados."},
        )

    return JSONResponse(
        status_code=409,
        content={"detail": "O registo viola uma regra de integridade da base de dados."},
    )


@app.exception_handler(IntegrityError)
async def tratar_erro_integridade(request: Request, exc: IntegrityError):
    return _erro_integridade(exc)


@app.exception_handler(DataError)
async def tratar_erro_dados(request: Request, exc: DataError):
    return _erro_integridade(exc)





app.include_router(estado_concurso_router)
app.include_router(concurso_router)

logger.info("A iniciar aplicação")
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Tabelas da base de dados verificadas/criadas")
except Exception:
    logger.exception("Falha ao preparar a base de dados")
    raise
