from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # MongoDB
    mongodb_url: str = Field(..., alias="MONGODB_URL")
    mongodb_db_name: str = Field(default="resume_ai", alias="MONGODB_DB_NAME")

    # JWT
    jwt_secret: str = Field(..., alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=30, alias="JWT_EXPIRE_MINUTES")
    jwt_refresh_expire_days: int = Field(default=7, alias="JWT_REFRESH_EXPIRE_DAYS")

    # Ollama
    ollama_url: str = Field(default="http://localhost:11434/api/generate", alias="OLLAMA_URL")
    ollama_model: str = Field(default="gemma3:4b", alias="OLLAMA_MODEL")

    # Uploads
    upload_folder: str = Field(default="uploads", alias="UPLOAD_FOLDER")
    max_upload_size: int = Field(default=5 * 1024 * 1024, alias="MAX_UPLOAD_SIZE")  # 5MB

    class Config:
        env_file = ".env"
        populate_by_name = True
# Voice / STT / TTS
    whisper_model_size: str = Field(default="base", alias="WHISPER_MODEL_SIZE")
    whisper_device: str = Field(default="cpu", alias="WHISPER_DEVICE")
    whisper_compute_type: str = Field(default="int8", alias="WHISPER_COMPUTE_TYPE")
    tts_rate: int = Field(default=175, alias="TTS_RATE")

settings = Settings()