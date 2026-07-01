import os
from typing import Literal

from groq import Groq

from app.config import settings


class LLMClient:
    """
    OO wrapper around the Groq client to generate SQL from English.

    Responsibilities:
    - Hold model name and API key.
    - Provide focused methods for different tasks (DDL vs SELECT queries).
    """

    def __init__(self, api_key: str | None = None, model_name: str | None = None) -> None:
        self.api_key = api_key or settings.groq_api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Groq API key is not set. Define GROQ_API_KEY or groq_api_key in environment."
            )
        self.model_name = model_name or settings.llm_model_name
        self.client = Groq(api_key=self.api_key)

    def _chat(self, system_prompt: str, user_prompt: str, temperature: float = 0.1) -> str:
        """
        Internal helper to send a chat completion request and return the content.
        """
        resp = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )
        return resp.choices[0].message.content.strip()

    def generate_sql(
        self,
        task_type: Literal["ddl", "query"],
        description: str,
        schema_text: str | None = None,
    ) -> str:
        """
        Single entry point to generate SQL. Uses different system/user prompts
        depending on task_type.
        """
        if task_type == "ddl":
            system_prompt = "You write only SQLite DDL statements (CREATE TABLE, CREATE INDEX, etc.)."
            user_prompt = f"""
You are an assistant that writes ONLY SQLite DDL statements.

Rules:
- Output ONLY SQL, no explanations, no comments.
- Use valid SQLite syntax.
- Use snake_case for table and column names.
- If a database name is mentioned, ignore it (SQLite uses files, not CREATE DATABASE).
- Do not insert data, only create the schema.

English description:
\"\"\"{description}\"\"\"
"""
        elif task_type == "query":
            if schema_text is None:
                schema_text = "No schema available."
            system_prompt = "You write only SQLite SELECT queries."
            user_prompt = f"""
You are an assistant that writes ONLY a single SQLite SELECT statement.

Schema:
{schema_text}

Task:
- Write ONE SQL SELECT that satisfies this request:
\"\"\"{description}\"\"\"
- Output ONLY SQL, no explanations, no comments.
- Do NOT modify the schema.
- Do NOT use DROP, DELETE, UPDATE, INSERT.
"""
        else:
            raise ValueError(f"Unsupported task_type: {task_type}")

        return self._chat(system_prompt, user_prompt)