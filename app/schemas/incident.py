from typing import Literal

from pydantic import BaseModel, Field


class IncidentInput(BaseModel):
    incident_id: str = Field(..., min_length=1)
    service: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1)
    logs: str = Field(..., min_length=1)


class IncidentReport(BaseModel):
    # Literal prevents the LLM from inventing values like "SUPER HIGH" or "P0-ish".
    severity: Literal["low", "medium", "high", "critical"]
    root_cause: str = Field(..., min_length=1)
    # Bounding confidence prevents nonsensical outputs like 1.5 or -0.2.
    confidence: float = Field(..., ge=0.0, le=1.0)
    # Evidence forces the model to cite log lines/IDs instead of guessing.
    evidence: list[str] = Field(default_factory=list)
    recommended_action: str = Field(..., min_length=1)
    # Safety default: human must approve operational actions unless explicitly cleared.
    requires_human_approval: bool = True
