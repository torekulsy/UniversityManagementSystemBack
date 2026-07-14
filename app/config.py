from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "University Management System"
    environment: str = "development"
    secret_key: str = "change-this-secret-key"
    access_token_expire_minutes: int = 120
    database_server: str = Field(default=r"192.168.15.100\MSSQLSERVER2019,1419")
    database_name: str = "UniversityManagementSystem"
    database_user: str = "sa"
    database_password: str = "S123456_"
    database_driver: str = "ODBC Driver 17 for SQL Server"
    backend_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def sqlalchemy_database_uri(self) -> str:
        odbc = (
            f"DRIVER={{{self.database_driver}}};"
            f"SERVER={self.database_server};"
            f"DATABASE={self.database_name};"
            f"UID={self.database_user};"
            f"PWD={self.database_password};"
            "TrustServerCertificate=yes;"
        )
        return f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc)}"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
