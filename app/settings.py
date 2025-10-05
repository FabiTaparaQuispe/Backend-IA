from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    APP_SETTING: str = "default_value"
    GEMINI_API_KEY: str
    GEMINI_MODEL: str
    NEO4J_URI: str
    NEO4J_USERNAME: str
    NEO4J_PASSWORD: str
    NEO4J_NODES: str
    NEO4J_LIMIT: int

@lru_cache()
def get_settings():
    return Settings() # type: ignore