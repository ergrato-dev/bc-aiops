"""Contrato que cumple el servicio de cualquier dominio. No lo modifiques."""

from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_create_and_read(client, domain):
    created = client.post(f"/{domain['resource']}", json=domain["example"])
    assert created.status_code == 201, created.text
    assert client.get(created.headers["Location"]).json() == created.json()


def test_every_field_of_the_example_is_required(client, domain):
    for field in domain["example"]:
        body = {key: value for key, value in domain["example"].items() if key != field}
        assert client.post(f"/{domain['resource']}", json=body).status_code == 422, field


@pytest.mark.parametrize("stock_id", [0, -1, 10**20, "x"])
def test_rejects_invalid_stock_id(client, domain, stock_id):
    body = domain["example"] | {domain["stock"]["field"]: stock_id}
    assert client.post(f"/{domain['resource']}", json=body).status_code == 422


def test_rejects_unknown_fields(client, domain):
    body = domain["example"] | {"role": "admin"}
    assert client.post(f"/{domain['resource']}", json=body).status_code == 422


def test_unknown_ids_are_not_found(client, domain):
    body = domain["example"] | {domain["stock"]["field"]: 2_000_000_000}
    assert client.post(f"/{domain['resource']}", json=body).status_code == 404
    assert client.get(f"/{domain['resource']}/2000000000").status_code == 404


def test_last_unit_is_given_only_once(client, domain, set_stock):
    set_stock(1)
    url = f"/{domain['resource']}"
    with ThreadPoolExecutor(10) as pool:
        codes = list(pool.map(lambda _: client.post(url, json=domain["example"]).status_code, range(10)))
    assert sorted(codes) == [201] + [409] * 9


def test_list_is_limited(client, domain):
    url = f"/{domain['resource']}"
    for _ in range(2):
        client.post(url, json=domain["example"])
    assert len(client.get(url).json()) == 2
    assert len(client.get(url, params={"limit": 1}).json()) == 1
    assert client.get(url, params={"limit": 1_000_000}).status_code == 422


def test_text_filters_are_not_sql(client, domain):
    url = f"/{domain['resource']}"
    client.post(url, json=domain["example"])
    parameters = client.get("/openapi.json").json()["paths"][url]["get"]["parameters"]
    filters = [p["name"] for p in parameters if "'string'" in str(p["schema"])]
    assert filters, "el listado necesita al menos un filtro de texto"
    for name in filters:
        response = client.get(url, params={name: "x' OR '1'='1"})
        assert response.status_code == 422 or response.json() == [], name


def test_service_user_has_minimum_privileges(client, domain, app_connection):
    for statement in (
        f"DELETE FROM {domain['resource']}",
        f"DROP TABLE {domain['resource']}",
        f"DELETE FROM {domain['stock']['table']}",
        "CREATE TABLE intruder (id integer)",
        "SELECT * FROM schema_migrations",
    ):
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            app_connection.execute(statement)
        app_connection.rollback()


def test_every_table_and_column_has_a_comment(owner):
    missing = owner.execute("""
        SELECT c.relname, a.attname
        FROM pg_class c
        JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum > 0 AND NOT a.attisdropped
        WHERE c.relkind = 'r' AND c.relnamespace = 'public'::regnamespace
          AND (obj_description(c.oid, 'pg_class') IS NULL
               OR col_description(c.oid, a.attnum) IS NULL)
    """).fetchall()
    assert missing == []


def test_without_database_it_is_alive_but_not_ready(monkeypatch):
    # En esta dirección no hay ningún PostgreSQL: simula que se cayó.
    monkeypatch.setenv("DB_HOST", "127.0.0.1")
    with TestClient(app, raise_server_exceptions=False) as broken:
        assert broken.get("/health").status_code == 200
        response = broken.get("/ready")
    assert response.status_code == 503
    assert "127.0.0.1" not in response.text
