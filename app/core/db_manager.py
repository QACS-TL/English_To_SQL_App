import sqlite3
from pathlib import Path
from typing import List, Tuple, Any


class DBManager:
    """
    Encapsulates SQLite operations:
    - Initialize/clear DB.
    - Execute DDL and queries.
    - Introspect schema for LLM context.
    """

    def __init__(self, db_file: str) -> None:
        self.db_file = db_file
        Path(self.db_file).parent.mkdir(parents=True, exist_ok=True)

    def execute_ddl(self, ddl_sql: str) -> None:
        """
        Execute DDL (CREATE TABLE, etc.). Multiple statements separated by ';'.
        """
        conn = sqlite3.connect(self.db_file)
        try:
            cur = conn.cursor()
            for stmt in ddl_sql.split(";"):
                stmt = stmt.strip()
                if stmt:
                    cur.execute(stmt)
            conn.commit()
        finally:
            conn.close()

    def clear_schema(self) -> None:
        """
        Clear existing tables/views/indexes from the database.
        Used when regenerating schema from scratch.
        """
        conn = sqlite3.connect(self.db_file)
        try:
            cur = conn.cursor()
            # Drop user tables and views
            cur.execute(
                "SELECT name, type FROM sqlite_master WHERE name NOT LIKE 'sqlite_%';"
            )
            for name, obj_type in cur.fetchall():
                if obj_type in ("table", "view"):
                    cur.execute(f"DROP {obj_type} IF EXISTS {name};")
                elif obj_type in ("index", "trigger"):
                    cur.execute(f"DROP {obj_type} IF EXISTS {name};")
            conn.commit()
        finally:
            conn.close()

    def execute_query(self, sql: str) -> Tuple[List[str], List[Tuple[Any, ...]]]:
        """
        Execute a SELECT statement and return (columns, rows).
        """
        conn = sqlite3.connect(self.db_file)
        try:
            cur = conn.cursor()
            cur.execute(sql)
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []
            return columns, rows
        finally:
            conn.close()

    def get_schema_text(self) -> str:
        """
        Return a human-readable schema description for the current database.
        """
        conn = sqlite3.connect(self.db_file)
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
            )
            tables = [row[0] for row in cur.fetchall()]

            schema_lines: list[str] = []
            for table in tables:
                schema_lines.append(f"Table {table}:")
                cur.execute(f"PRAGMA table_info({table});")
                for cid, name, col_type, notnull, dflt_value, pk in cur.fetchall():
                    pk_flag = " PRIMARY KEY" if pk else ""
                    nn_flag = " NOT NULL" if notnull else ""
                    schema_lines.append(f"  - {name} {col_type}{pk_flag}{nn_flag}")
                schema_lines.append("")  # blank line between tables

            return "\n".join(schema_lines) if schema_lines else "No tables found."
        finally:
            conn.close()