import pytest
from pydantic import ValidationError

from app.schemas.incident import IncidentReport


def test_valid_incident_report() -> None:
    report = IncidentReport(
        severity="high",
        root_cause="PostgreSQL connection pool exhausted on payment-api",
        confidence=0.86,
        evidence=["2026-12-24 08:12:01 ERROR pool timeout after 10s"],
        recommended_action="Increase pool max_size and inspect slow queries",
        requires_human_approval=True,
    )
    assert report.severity == "high"
    assert 0.0 <= report.confidence <= 1.0

def test_invalid_confidence_raises() -> None:
    with pytest.raises(ValidationError):
        IncidentReport(
            severity="high",
            root_cause="Timeout",
            confidence=1.5,  # Out of bounds (must be <= 1.0)
            recommended_action="Restart",
        )

def test_invalid_severity_raises() -> None:
    with pytest.raises(ValidationError):
        IncidentReport(
            severity="catastrophic",  # Not in Literal
            root_cause="Timeout",
            confidence=0.7,
            recommended_action="Restart",
        )