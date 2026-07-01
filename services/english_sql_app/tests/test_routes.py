from fastapi.testclient import TestClient

from app.main import app
from app.config import settings
from app.core.db_manager import DBManager


class FakeLLMClientForRoutes:
    def generate_sql(self, task_type, description, schema_text=None):
        if task_type == "ddl":
            return """
            CREATE TABLE books (
                id INTEGER PRIMARY KEY,
                title TEXT
            );
            """
        elif task_type == "query":
            return "SELECT * FROM books;"


def test_index_route():
    client = TestClient(app)
    resp = client.get("/")
    assert resp.status_code == 200
    assert "English → SQLite" in resp.text


def test_schema_and_query_routes(monkeypatch):
    # Monkeypatch services in main to use fake LLM
    from app.main import schema_service, query_service

    fake_llm = FakeLLMClientForRoutes()
    monkeypatch.setattr(schema_service, "llm_client", fake_llm)
    monkeypatch.setattr(query_service, "llm_client", fake_llm)

    client = TestClient(app)

    # Create schema
    resp = client.post("/schema", data={"description": "A books table."})
    assert resp.status_code == 200
    assert "Generated DDL SQL" in resp.text

    # Insert data
    db_manager = DBManager(settings.db_file)
    db_manager.execute_ddl("INSERT INTO books(title) VALUES('Test Book');")

    # Run query
    resp = client.post("/query", data={"prompt": "Show all books."})
    assert resp.status_code == 200
    assert "Generated SQL" in resp.text
    assert "Test Book" in resp.text