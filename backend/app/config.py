from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env')

    app_name: str = 'LiteHIS'
    database_url: str = 'postgresql+psycopg://postgres:postgres@localhost:5432/litehis'
    jwt_secret_key: str = 'dev-secret'
    jwt_algorithm: str = 'HS256'
    access_token_expire_minutes: int = 480
    cors_origins: str = 'http://localhost:5173,http://localhost'

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(',') if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
