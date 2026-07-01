from pathlib import Path

from app.core.db_manager import DBManager


def test_db_manager_ddl_and_schema(tmp_path: Path):
    db_file = tmp_path / "test.db"
    manager = DBManager(str(db_file))

    ddl_sql = """
    CREATE TABLE books (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        author TEXT,
        year INTEGER
    );
    """
    manager.execute_ddl(ddl_sql)

    schema_text = manager.get_schema_text()
    assert "Table books:" in schema_text
    assert "title TEXT" in schema_text


def test_db_manager_query(tmp_path: Path):
    db_file = tmp_path / "test_query.db"
    manager = DBManager(str(db_file))
    manager.execute_ddl(
        """
        CREATE TABLE books (
            id INTEGER PRIMARY KEY,
            title TEXT,
            year INTEGER
        );
        """
    )
    # Insert data
    manager.execute_ddl("INSERT INTO books(title, year) VALUES('Book A', 2010);")
    manager.execute_ddl("INSERT INTO books(title, year) VALUES('Book B', 2020);")

    columns, rows = manager.execute_query("SELECT * FROM books ORDER BY year;")
    assert columns == ["id", "title", "year"]
    assert len(rows) == 2
    assert rows[0][1] == "Book A"