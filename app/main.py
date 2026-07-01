from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path

from app.config import settings
from app.core.llm_client import LLMClient
from app.core.db_manager import DBManager
from app.core.schema_service import SchemaService
from app.core.query_service import QueryService

app = FastAPI()

BASE_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Instantiate core services once (single DB file)
llm_client = LLMClient()
db_manager = DBManager(settings.db_file)
schema_service = SchemaService(llm_client=llm_client, db_manager=db_manager)
query_service = QueryService(llm_client=llm_client, db_manager=db_manager)


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "db_file": settings.db_file,
        },
    )


@app.post("/schema")
async def create_schema(
    request: Request,
    description: str = Form(...),
):
    error: str | None = None
    ddl_sql: str | None = None
    try:
        ddl_sql = schema_service.create_schema_from_description(description)
    except Exception as e:
        error = str(e)

    return templates.TemplateResponse(
        "schema_result.html",
        {
            "request": request,
            "description": description,
            "schema_sql": ddl_sql,
            "db_file": settings.db_file,
            "error": error,
        },
    )


@app.post("/query")
async def run_query(
    request: Request,
    prompt: str = Form(...),
):
    error: str | None = None
    query_sql: str | None = None
    columns: list[str] | None = None
    rows: list[tuple] | None = None

    try:
        result = query_service.run_query_from_description(prompt)
        query_sql = result.sql
        columns = result.columns
        rows = result.rows
    except Exception as e:
        error = str(e)

    return templates.TemplateResponse(
        "query_result.html",
        {
            "request": request,
            "db_file": settings.db_file,
            "prompt": prompt,
            "query_sql": query_sql,
            "columns": columns,
            "rows": rows,
            "error": error,
        },
    )