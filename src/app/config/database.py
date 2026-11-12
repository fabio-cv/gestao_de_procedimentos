from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base    
from .settings import settings

DB_URL = settings.db_url

engine = create_engine(
    DB_URL,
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
