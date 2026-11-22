import os

# Test configuration must be in place before any app module is imported.
os.environ["DALA_SECRET_KEY"] = "test-secret-key-0123456789abcdef-not-for-prod"
os.environ["DALA_ADMIN_API_KEY"] = "test-admin-key-123456"
os.environ["DALA_DATABASE_URL"] = "sqlite://"
os.environ["DALA_PASSWORD_ITERATIONS"] = "1000"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db.database import Database  # noqa: E402
from scripts.init_db import run_sql_files  # noqa: E402


@pytest.fixture
def database():
    """Fresh in-memory DB built from the real schema.sql + seed.sql."""
    Database.reset()
    db = Database("sqlite://")
    raw = db.engine.raw_connection()
    try:
        run_sql_files(raw.driver_connection)
    finally:
        raw.close()
    yield db
    Database.reset()


@pytest.fixture
def session(database):
    s = database.session_factory()
    yield s
    s.close()


@pytest.fixture
def client(database):
    from app.core.config import get_settings
    from app.main import create_app

    with TestClient(create_app(get_settings())) as c:
        yield c


def register(client, email="aigerim@mail.kz", password="steppe-wind-42", name="Айгерім"):
    r = client.post("/api/auth/register", json={"email": email, "password": password, "full_name": name})
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
