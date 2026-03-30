from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Groq — used for chat completions
    groq_api_key: str
    chat_model: str = "llama-3.1-8b-instant"

    # Gemini — used only for embeddings (free, no regional restriction)
    gemini_api_key: str
    embed_model: str = "gemini-embedding-001"

    chunk_size: int = 500
    chunk_overlap: int = 50
    default_top_k: int = 4


settings = Settings()
