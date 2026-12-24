from pathlib import Path

from app.rag.ingest import Chunk, ingest_log_file, ingest_markdown_runbook
from app.rag.retriever import bm25_search

_RUNBOOKS_DIR = Path("data/runbooks")
_LOGHUB_FILE = Path("data/raw/Apache_2k.log")

# Strict allowlists prevent LLMs (or prompt injections) from reading arbitrary files
# or probing unknown internal services.
_ALLOWED_RUNBOOKS = {"payment_api_500.md"}
_ALLOWED_SERVICES = {"payment-api", "auth-service", "order-api", "gateway"}


def _load_corpus() -> list[Chunk]:
    chunks: list[Chunk] = []
    for name in _ALLOWED_RUNBOOKS:
        path = _RUNBOOKS_DIR / name
        if path.exists():
            chunks.extend(ingest_markdown_runbook(path))
    if _LOGHUB_FILE.exists():
        chunks.extend(ingest_log_file(_LOGHUB_FILE, max_lines=200))
    return chunks


def search_logs(query: str, top_k: int = 5) -> list[dict]:
    """MCP Tool: Search Loghub logs + allowlisted runbooks with citations."""
    safe_top_k = max(1, min(top_k, 10))  # Cap output to protect token budgets.
    results = bm25_search(query, _load_corpus(), top_k=safe_top_k)
    return [c.model_dump() for c in results]


def get_runbook(name: str) -> dict:
    """MCP Tool: Fetch an allowlisted Markdown runbook (blocks path traversal)."""
    if name not in _ALLOWED_RUNBOOKS:
        return {"error": "RUNBOOK_NOT_ALLOWED", "allowed": sorted(_ALLOWED_RUNBOOKS)}
    path = _RUNBOOKS_DIR / name
    if not path.exists():
        return {"error": "RUNBOOK_NOT_FOUND", "name": name}
    return {"name": name, "content": path.read_text(encoding="utf-8")}


def check_service_health(service: str) -> dict:
    """MCP Tool: Return bounded health metadata for an allowlisted service."""
    if service not in _ALLOWED_SERVICES:
        return {"error": "SERVICE_NOT_ALLOWED", "allowed": sorted(_ALLOWED_SERVICES)}
    # Simulated status for local dev; swap to real HTTP/Prometheus check in prod.
    return {"service": service, "status": "degraded" if service == "payment-api" else "ok"}