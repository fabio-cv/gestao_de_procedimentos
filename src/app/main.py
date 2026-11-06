import logging

from fastapi import FastAPI

from .config import settings
from .config.database import Base, engine
from .routes.concurso_routes import router as concurso_router
from .routes.estado_concurso_routes import router as estado_concurso_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    debug=settings.debug,
    swagger_ui_parameters={"operationsSorter": "method"}
)
app.include_router(estado_concurso_router)
app.include_router(concurso_router)

logger.info("A iniciar aplicação")
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Tabelas da base de dados verificadas/criadas")
except Exception:
    logger.exception("Falha ao preparar a base de dados")
    raise
