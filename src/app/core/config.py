from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://caloriecounter_user:password@localhost:5432/caloriecounter"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True
    estimation_debug: bool = False

    llm_provider: str = "gemini"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.0-flash"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llava"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o"

    usda_api_key: str | None = None
    uploads_dir: str = "/tmp/caloriecounter/uploads"


settings = Settings()
