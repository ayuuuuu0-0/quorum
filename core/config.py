from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    GEMINI_API_KEY: str = Field(default="your_gemini_api_key_here")

    # Databases
    POSTGRES_URL: str = Field(default="postgresql://postgres:password@localhost:5432/quorum")
    REDIS_URL: str = Field(default="redis://localhost:6379")
    QDRANT_URL: str = Field(default="http://localhost:6333")

    # Streaming
    KAFKA_BROKER: str = Field(default="localhost:9092")
    KAFKA_TOPIC: str = Field(default="quorum-trajectories")

    # Model Routing Settings
    CONFIDENCE_THRESHOLD: float = Field(default=0.7)

settings = Settings()
