from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "EnterpriseOps AI"
    app_env: str = "development"
    request_timeout_seconds: float = 10.0

    # OpenAI-compatible LLM endpoint.
    # Defaults target local Ollama so tests/dev work with zero paid API spend.
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"
    llm_model: str = "llama3.2"


settings = Settings()