from app.core.schema_service import SchemaService
from app.core.db_manager import DBManager


class FakeLLMClient:
    def generate_sql(self, task_type, description, schema_text=None):
        assert task_type == "ddl"
        return """
        CREATE TABLE books (
            id INTEGER PRIMARY KEY,
            title TEXT
        );
        """


def test_schema_service(tmp_path):
    db_file = tmp_path / "schema.db"
    db_manager = DBManager(str(db_file))
    llm_client = FakeLLMClient()
    service = SchemaService(llm_client=llm_client, db_manager=db_manager)

    ddl_sql = service.create_schema_from_description("A table for books.")
    assert "CREATE TABLE books" in ddl_sql

    schema_text = db_manager.get_schema_text()
    assert "Table books:" in schema_text