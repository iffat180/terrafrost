"""Run once to create tables from the SQLAlchemy models. Later steps will
switch to Alembic migrations once the schema needs to evolve safely."""
from app.database import Base, engine
from app import models  # noqa: F401 - import so the models register with Base

Base.metadata.create_all(bind=engine)
print("Tables created:", list(Base.metadata.tables.keys()))
