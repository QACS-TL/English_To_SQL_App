from app.core.query_service import QueryService
from app.core.db_manager import DBManager


class FakeLLMClient:
    def generate_sql(self, task_type, description, schema_text=None):
        assert task_type == "query"
        return "SELECT * FROM books ORDER BY year;"


def test_query_service(tmp_path):
    db_file = tmp_path / "query.db"
    db_manager = DBManager(str(db_file))
    db_manager.execute_ddl(
        """
        CREATE TABLE books (
            id INTEGER PRIMARY KEY,
            title TEXT,
            year INTEGER
        );
        """
    )
    db_manager.execute_ddl("INSERT INTO books(title, year) VALUES('Book A', 2010);")
    db_manager.execute_ddl("INSERT INTO books(title, year) VALUES('Book B', 2020);")

    llm_client = FakeLLMClient()
    service = QueryService(llm_client=llm_client, db_manager=db_manager)

    result = service.run_query_from_description("Show all books ordered by year.")
    assert result.sql.lower().startswith("select * from books")
    assert len(result.rows) == 2
    assert result.rows[0][1] == "Book A"