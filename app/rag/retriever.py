import math
import re
from collections import Counter

from app.rag.ingest import Chunk

_TOKEN_RE = re.compile(r"[a-z0-9_]+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def bm25_search(
    query: str, chunks: list[Chunk], top_k: int = 5, k1: float = 1.5, b: float = 0.75
) -> list[Chunk]:
    """Rank chunks using BM25 lexical scoring (exact error codes & terms)."""
    if not chunks:
        return []
    docs = [_tokenize(c.text) for c in chunks]
    avg_len = sum(len(d) for d in docs) / len(docs) or 1.0
    n_docs = len(docs)

    # Document frequency for IDF weighting (rare error codes score higher than "the").
    df: Counter[str] = Counter()
    for d in docs:
        for term in set(d):
            df[term] += 1

    query_terms = _tokenize(query)
    scored: list[tuple[float, Chunk]] = []
    for chunk, tokens in zip(chunks, docs, strict=True):
        tf = Counter(tokens)
        score = 0.0
        for term in query_terms:
            if term not in tf:
                continue
            idf = math.log((n_docs - df[term] + 0.5) / (df[term] + 0.5) + 1.0)
            denom = tf[term] + k1 * (1.0 - b + b * (len(tokens) / avg_len))
            score += idf * (tf[term] * (k1 + 1.0)) / denom
        if score > 0:
            scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]]


def reciprocal_rank_fusion(
    ranked_lists: list[list[Chunk]], top_k: int = 5, k: int = 60
) -> list[Chunk]:
    """Merge multiple ranked result lists without fragile score scaling.

    Why: BM25 scores (0..25) and cosine similarity (0..1) live on different
    scales. RRF uses only rank positions: 1 / (k + rank).
    """
    scores: dict[str, float] = {}
    by_id: dict[str, Chunk] = {}

    for results in ranked_lists:
        for rank, chunk in enumerate(results, start=1):
            by_id[chunk.chunk_id] = chunk
            scores[chunk.chunk_id] = scores.get(chunk.chunk_id, 0.0) + 1.0 / (k + rank)

    ranked_ids = sorted(scores, key=lambda cid: scores[cid], reverse=True)
    return [by_id[cid] for cid in ranked_ids[:top_k]]