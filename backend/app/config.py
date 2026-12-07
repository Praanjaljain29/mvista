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

    # ML model settings
    vista_models_dir: str = "./exp_8-12"
    exp08_checkpoint: str = "vista_cpu_visual_encoder_exp08.pt"
    exp09_checkpoint: str = "vista_exp09_temporal_encoder.pt"
    blip_model_id: str = "Salesforce/blip-image-captioning-base"
    qwen_model_id: str = "Qwen/Qwen2.5-0.5B-Instruct"
    minilm_model_id: str = "sentence-transformers/all-MiniLM-L6-v2"
    smolvlm2_adapter_path: str = ""
    smolvlm2_base_model_id: str = "HuggingFaceTB/SmolVLM2-256M-Video-Instruct"
    smolvlm2_enabled: bool = False
    inference_device: str = "cpu"
    inference_threads: int = 4

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
