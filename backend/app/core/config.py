from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CHARINGAN-SN-AI"
    app_env: str = "development"
    ollama_base_url: str = "http://localhost:11434"
    ollama_default_model: str = "llama3.2"
    ollama_timeout: float = 120.0
    database_url: str = "sqlite:///./charingan_ai.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
