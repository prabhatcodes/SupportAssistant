from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://support:support@localhost:5432/support"
    redis_url: str = "redis://localhost:6379/0"
    gemini_api_key: str = ""
    flash_model: str = "gemini-3.6-flash"
    pro_model: str = "gemini-3.1-pro"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_tool_rounds: int = 6
    rate_limit_per_min: int = 30

    # USD per 1M tokens; override if your pricing differs
    flash_price_in: float = 0.30
    flash_price_out: float = 2.50
    pro_price_in: float = 1.25
    pro_price_out: float = 10.00

    class Config:
        env_file = ".env"


settings = Settings()
