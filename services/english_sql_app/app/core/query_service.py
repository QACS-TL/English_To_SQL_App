from dataclasses import dataclass
from typing import List, Tuple, Any

from app.core.llm_client import LLMClient
from app.core.db_manager import DBManager


@dataclass
class QueryResult:
    sql: str
    columns: List[str]
    rows: List[Tuple[Any, ...]]


@dataclass
class QueryService:
    """
    Orchestrates English → SELECT and query execution.
    """

    llm_client: LLMClient
    db_manager: DBManager

    def run_query_from_description(self, description: str) -> QueryResult:
        """
        Use LLM to generate a SELECT statement, execute it, and return the result.
        """
        schema_text = self.db_manager.get_schema_text()
        query_sql = self.llm_client.generate_sql(
            task_type="query",
            description=description,
            schema_text=schema_text,
        )

        lower_sql = query_sql.lower()
        dangerous_keywords = ["drop ", "delete ", "update ", "insert "]
        if any(kw in lower_sql for kw in dangerous_keywords):
            raise ValueError("Generated query contains potentially dangerous statements.")

        columns, rows = self.db_manager.execute_query(query_sql)
        return QueryResult(sql=query_sql, columns=columns, rows=rows)