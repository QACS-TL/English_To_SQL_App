from dataclasses import dataclass

from app.core.llm_client import LLMClient
from app.core.db_manager import DBManager


@dataclass
class SchemaService:
    """
    Orchestrates English → DDL and DB schema creation.
    """

    llm_client: LLMClient
    db_manager: DBManager

    def create_schema_from_description(self, description: str) -> str:
        """
        Use LLM to generate DDL, clear existing schema, and apply new schema.
        Returns the generated SQL.
        """
        ddl_sql = self.llm_client.generate_sql(task_type="ddl", description=description)

        # Basic safety filter
        dangerous_keywords = ["drop ", "delete ", "update ", "insert "]
        lower_sql = ddl_sql.lower()
        if any(kw in lower_sql for kw in dangerous_keywords):
            raise ValueError("Generated DDL contains potentially dangerous statements.")

        self.db_manager.clear_schema()
        self.db_manager.execute_ddl(ddl_sql)
        return ddl_sql