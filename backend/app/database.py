from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# The Engine is the main connection factory that talks to Postgres
engine = create_engine(settings.DATABASE_URL)

# SessionLocal creates a new database session for each API request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Base class that all our SQLAlchemy database models will inherit from
class Base(DeclarativeBase):
    pass


# FastAPI dependency: opens a session for a request, then always closes it
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
