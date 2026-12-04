"""Shared test fixtures: isolated per-test SQLite databases (SEC-009).

An isolated temporary/in-memory SQLite database is used by every test so
automated tests never touch the local development database
(backend/data/knowflow.db) — see design/security-design.md §7 (SEC-009).
"""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401 - register all models on Base.metadata
from app.database.base import Base
from app.database.session import enable_sqlite_foreign_keys, get_db
from app.main import app


@pytest.fixture
def db_session() -> Generator:
    """A fresh in-memory SQLite session with all tables created, per test."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    enable_sqlite_foreign_keys(test_engine)
    Base.metadata.create_all(bind=test_engine)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        test_engine.dispose()


@pytest.fixture
def client(tmp_path) -> Generator[TestClient, None, None]:
    test_db_path = tmp_path / "test_knowflow.db"
    test_engine = create_engine(
        f"sqlite:///{test_db_path.as_posix()}", connect_args={"check_same_thread": False}
    )
    enable_sqlite_foreign_keys(test_engine)
    Base.metadata.create_all(bind=test_engine)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    def override_get_db() -> Generator:
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    # Exposes the test's own session factory so tests can seed data directly
    # into the same database the app is using (no separate seed fixture).
    test_client.session_factory = TestSessionLocal
    with test_client:
        yield test_client
    app.dependency_overrides.clear()
    test_engine.dispose()
