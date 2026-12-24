import httpx

from app.core.config import settings
from app.schemas.incident import IncidentInput, IncidentReport

SYSTEM_PROMPT = (
    "You are an enterprise SRE incident investigator. "
    "Respond ONLY with valid JSON matching this schema: "
    "{severity: low|medium|high|critical, root_cause: string, "
    "confidence: 0.0-1.0, evidence: string[], "
    "recommended_action: string, requires_human_approval: boolean}."
)

class LLMClient:
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        # Reuse the shared pooled client instead of creating a new one per call.
        self._http = http_client

    async def analyze_incident(self, incident: IncidentInput) -> IncidentReport:
        payload = {
            "model": settings.llm_model,
            "temperature": 0.0,  # Low temp = more consistent, deterministic JSON
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Incident ID: {incident.incident_id}\n"
                        f"Service: {incident.service}\n"
                        f"Question: {incident.question}\n"
                        f"Logs:\n{incident.logs}"
                    ),
                },
            ],
        }
        headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
        url = f"{settings.llm_base_url.rstrip('/')}/chat/completions"

        response = await self._http.post(url, json=payload, headers=headers)
        response.raise_for_status()

        raw_content = response.json()["choices"][0]["message"]["content"]
        # Validation gate: raises ValidationError if the LLM breaks our schema.
        return IncidentReport.model_validate_json(raw_content)