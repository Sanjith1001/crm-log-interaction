from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/crm"
    groq_api_key: str = ""
    groq_model_router: str = "openai/gpt-oss-20b"
    groq_model_responder: str = "openai/gpt-oss-120b"
    jwt_secret: str = "change-me"


settings = Settings()

