from pathlib import Path

from pydantic import BaseModel


class Chunk(BaseModel):
    """One retrievable piece of evidence with source metadata for citations."""

    chunk_id: str
    source: str
    line_no: int
    text: str


def ingest_log_file(path: Path, max_lines: int = 500) -> list[Chunk]:
    """Read a real server log file line-by-line into citable Chunks."""
    chunks: list[Chunk] = []
    for line_no, line in enumerate(
        path.read_text(encoding="utf-8", errors="replace").splitlines()[:max_lines],
        start=1,
    ):
        cleaned = line.strip()
        if not cleaned:
            continue
        chunks.append(
            Chunk(
                chunk_id=f"{path.name}:L{line_no}",
                source=path.name,
                line_no=line_no,
                text=cleaned,
            )
        )
    return chunks


def ingest_markdown_runbook(path: Path) -> list[Chunk]:
    """Split a Markdown runbook by section headings (##) for clean retrieval."""
    chunks: list[Chunk] = []
    sections = path.read_text(encoding="utf-8").split("\n## ")
    for idx, section in enumerate(sections, start=1):
        cleaned = section.strip()
        if not cleaned:
            continue
        text = cleaned if idx == 1 else f"## {cleaned}"
        chunks.append(
            Chunk(
                chunk_id=f"{path.name}:S{idx}",
                source=path.name,
                line_no=idx,
                text=text,
            )
        )
    return chunks