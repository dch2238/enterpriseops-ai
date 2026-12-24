from pathlib import Path

from app.rag.ingest import ingest_log_file, ingest_markdown_runbook


def test_ingest_log_file_reads_loghub() -> None:
    path = Path("data/raw/Apache_2k.log")
    chunks = ingest_log_file(path, max_lines=50)
    assert len(chunks) > 0
    assert chunks[0].chunk_id == "Apache_2k.log:L1"
    assert chunks[0].source == "Apache_2k.log"


def test_ingest_markdown_runbook_splits_sections() -> None:
    path = Path("data/runbooks/payment_api_500.md")
    chunks = ingest_markdown_runbook(path)
    assert len(chunks) >= 3
    assert chunks[0].source == "payment_api_500.md"