import os

# Must be set before app.security is first imported anywhere (it reads
# JWT_SECRET at import time), so this has to run before any `import app...`
# below or in a test module pytest might import first.
os.environ.setdefault("JWT_SECRET", "test-secret-32-bytes-long-enough")
os.environ.setdefault("ADMIN_EMAIL", "admin@booksy.com")
os.environ.setdefault("ADMIN_PASSWORD", "admin-password-123")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import create_engine

import app.db as db_module
import app.main as main_module
from app.main import create_app

ADMIN_EMAIL = os.environ["ADMIN_EMAIL"]
ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]


@pytest.fixture()
def engine(monkeypatch):
    """A fresh in-memory SQLite engine, isolated per test.

    StaticPool keeps every connection on the same in-memory database for
    the life of the engine — a plain pool would hand out a brand new
    (empty) in-memory DB per connection. Both app.db.engine and
    app.main.engine are patched: routes resolve `engine` dynamically via
    get_db, but app.main imported the name directly at module load time,
    so it needs its own patch to pick up the test engine for lifespan
    table creation and admin auto-seeding.
    """
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    monkeypatch.setattr(db_module, "engine", test_engine)
    monkeypatch.setattr(main_module, "engine", test_engine)
    return test_engine


@pytest.fixture()
def client(engine):
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def admin_headers(client):
    resp = client.post(
        "/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
