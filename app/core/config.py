from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "EnterpriseOps AI"
    app_env: str = "development"
    request_timeout_seconds: float = 10.0

settings = Settings()