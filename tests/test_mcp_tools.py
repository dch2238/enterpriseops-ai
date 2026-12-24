from app.mcp_server.tools import check_service_health, get_runbook, search_logs


def test_search_logs_returns_cited_results() -> None:
    results = search_logs("QueuePool payment-api", top_k=3)
    assert len(results) > 0
    assert "chunk_id" in results[0]
    assert "source" in results[0]


def test_get_runbook_blocks_path_traversal() -> None:
    result = get_runbook("../../etc/passwd")
    assert result["error"] == "RUNBOOK_NOT_ALLOWED"


def test_get_runbook_allows_known_file() -> None:
    result = get_runbook("payment_api_500.md")
    assert "QueuePool" in result["content"]


def test_check_service_health_allowlist() -> None:
    assert check_service_health("payment-api")["status"] == "degraded"
    assert check_service_health("internal-admin")["error"] == "SERVICE_NOT_ALLOWED"