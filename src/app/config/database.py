from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker, declarative_base    
from .settings import settings

DB_URL = settings.db_url
database_url = make_url(DB_URL)
if database_url.get_backend_name() == "mysql":
    database_url = database_url.update_query_dict({"charset": "utf8mb4"})

engine = create_engine(
    database_url,
    pool_pre_ping=True, #evita conexão morta
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
