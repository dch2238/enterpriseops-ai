from pathlib import Path

from app.rag.ingest import Chunk, ingest_log_file, ingest_markdown_runbook
from app.rag.retriever import bm25_search, reciprocal_rank_fusion


def test_bm25_finds_payment_runbook_for_queuepool() -> None:
    chunks = ingest_markdown_runbook(
        Path("data/runbooks/payment_api_500.md")
    ) + ingest_log_file(Path("data/raw/Apache_2k.log"), max_lines=50)

    results = bm25_search("QueuePool limit payment-api", chunks, top_k=3)
    assert len(results) > 0
    assert results[0].source == "payment_api_500.md"


def test_rrf_boosts_chunk_present_in_both_lists() -> None:
    a = Chunk(chunk_id="A", source="s", line_no=1, text="a")
    b = Chunk(chunk_id="B", source="s", line_no=2, text="b")
    c = Chunk(chunk_id="C", source="s", line_no=3, text="c")

    # B appears in both lists, so RRF must rank B #1 above A and C.
    fused = reciprocal_rank_fusion([[a, b], [c, b]], top_k=3)
    assert fused[0].chunk_id == "B"