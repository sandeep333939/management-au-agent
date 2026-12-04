"""Application configuration loaded from environment variables and .env."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for Management AU Agent."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "management-au-agent"
    app_env: str = "development"
    debug: bool = True
    host: str = "127.0.0.1"
    port: int = 8000
    log_level: str = "INFO"

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/database/meetings.db"

    # Data directories
    data_dir: Path = Path("./data")
    meetings_dir: Path = Path("./data/meetings")
    transcripts_dir: Path = Path("./data/transcripts")

    # Audio & Transcription
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    vad_threshold: float = 0.5

    # Intelligence / Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # Integrations
    github_token: str = ""
    github_default_repo: str = ""
    calendar_credentials_path: str = ""
    calendar_id: str = "primary"

    # Telemetry
    otel_enabled: bool = False
    otel_service_name: str = "management-au-agent"

    def ensure_directories(self) -> None:
        """Create required local data directories if they do not exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.meetings_dir.mkdir(parents=True, exist_ok=True)
        self.transcripts_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "database").mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()

