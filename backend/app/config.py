from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./data/vista.db"
    data_dir: str = "./data"
    max_upload_size_mb: int = 2048
    allowed_video_extensions: list[str] = ["mp4", "mov", "mkv", "avi", "webm"]
    ffmpeg_path: str = "ffmpeg"
    ffprobe_path: str = "ffprobe"
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
