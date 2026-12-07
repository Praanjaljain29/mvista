"""Pydantic schemas for the research memory importer endpoints."""

from pydantic import BaseModel


class ImportRequest(BaseModel):
    """Body for POST /api/research/import when a path is supplied instead of a file."""

    archive_type: str  # 'exp10' | 'exp11' | 'exp12'
    archive_path: str | None = None  # optional: server-side path to the zip
    workspace_name: str = "Research Import"


class ImportReport(BaseModel):
    imported: int = 0
    skipped: int = 0
    failed: int = 0
    errors: list[str] = []


class ImportStatusResponse(BaseModel):
    job_id: str
    status: str  # 'queued' | 'running' | 'completed' | 'failed'
    report: ImportReport | None = None
