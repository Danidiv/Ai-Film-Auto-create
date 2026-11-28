from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Movie Studio"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://movie_admin:change_this_password@localhost:5432/movie_studio"
    redis_url: str = "redis://localhost:6379/0"
    data_dir: Path = Path("../data")
    max_upload_size_mb: int = 500
    cors_origins: str = "http://127.0.0.1:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
