"""Create missing tables and add newer columns. Additive only, safe to re-run."""
from sqlalchemy import text

from app import models  # noqa: F401 - registers the models
from app.database import Base, engine

NEW_COLUMNS = [
    "ALTER TABLE farms ADD COLUMN IF NOT EXISTS crop VARCHAR",
    "ALTER TABLE farms ADD COLUMN IF NOT EXISTS heat_threshold_c DOUBLE PRECISION NOT NULL DEFAULT 32",
    "ALTER TABLE farms ADD COLUMN IF NOT EXISTS alerts_enabled BOOLEAN NOT NULL DEFAULT TRUE",
    "ALTER TABLE users ADD COLUMN IF NOT EXISTS phone VARCHAR",
]


def run() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        for statement in NEW_COLUMNS:
            conn.execute(text(statement))
