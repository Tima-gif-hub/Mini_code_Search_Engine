from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "code_search"
    database_url: str | None = None

    # Search / embeddings
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    alpha_bm25: float = 0.6
    index_data_dir: str = "./data"

    # Misc
    reload_on_start: bool = True

    def get_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        if self.postgres_host and self.postgres_user and self.postgres_db:
            return (
                f"postgresql+psycopg2://{self.postgres_user}:"
                f"{self.postgres_password}@{self.postgres_host}:"
                f"{self.postgres_port}/{self.postgres_db}"
            )
        msg = "DATABASE_URL is required; configure PostgreSQL connection in .env"
        raise ValueError(msg)


class HealthStatus(BaseModel):
    status: str = "ok"


settings = Settings()
