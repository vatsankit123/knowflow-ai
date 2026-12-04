"""Creates all tables against the configured DATABASE_URL (TASK-002 step 9)."""

import app.models  # noqa: F401 - ensures every model is registered on Base.metadata
from app.database.base import Base
from app.database.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database initialized.")
