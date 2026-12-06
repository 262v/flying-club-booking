from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from tests.conftest import session_override


def test_healthz_needs_no_database(client: TestClient) -> None:
    # No database override: healthz must succeed without touching the database.
    response = client.get("/api/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readyz_ok_with_database(client: TestClient, db_engine: Engine) -> None:
    session_override(db_engine)
    response = client.get("/api/readyz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readyz_503_without_database(client: TestClient) -> None:
    unreachable = create_engine(
        "postgresql+psycopg://nobody:nobody@127.0.0.1:1/none",
        connect_args={"connect_timeout": 1},
    )
    session_override(unreachable)
    response = client.get("/api/readyz")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
