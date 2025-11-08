from pydantic_settings import BaseSettings
from typing import List
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings"""

    # Database - use absolute path relative to project root
    @property
    def database_url(self) -> str:
        project_root = Path(__file__).parent.parent.parent
        db_path = project_root / "data" / "prompt_qa.db"
        return f"sqlite:///{db_path}"

    _database_url: str = ""  # Dummy field for Pydantic

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True

    # CORS
    cors_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Provider config file path
    providers_config_path: str = "config/providers.json"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
