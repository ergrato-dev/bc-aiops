"""Preparación común de las pruebas de contrato. No lo modifiques."""

import json
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql

from app.config import Settings
from app.main import app
from app.migrate import migrate


@pytest.fixture(scope="session")
def domain() -> dict:
    return json.loads(Path("dominio.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def owner():
    """Conexión del propietario: prepara datos. El servicio nunca la usa."""
    settings = Settings()
    # Las pruebas borran datos: se niegan a trabajar en una base de datos que no sea de prueba.
    if not settings.db_name.endswith("_test"):
        pytest.exit(f"{settings.db_name} no es una base de datos de prueba", returncode=2)
    password = Path("/run/secrets/owner_password").read_text(encoding="utf-8").strip()
    conninfo = psycopg.conninfo.make_conninfo(settings.conninfo(), user="service_owner", password=password)
    migrate(conninfo)
    with psycopg.connect(conninfo, autocommit=True) as connection:
        yield connection


@pytest.fixture
def set_stock(owner, domain):
    def change(available: int) -> None:
        table = sql.Identifier(domain["stock"]["table"])
        owner.execute(sql.SQL("UPDATE {} SET available = %s").format(table), (available,))

    return change


@pytest.fixture
def client(owner, domain, set_stock):
    table = sql.Identifier(domain["resource"])
    owner.execute(sql.SQL("TRUNCATE {} RESTART IDENTITY CASCADE").format(table))
    set_stock(3)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def app_connection(owner):
    """Conexión con el mismo usuario que el servicio."""
    with psycopg.connect(Settings().conninfo()) as connection:
        yield connection
