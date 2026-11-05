"""Configuration settings for GoSafe&Lux backend."""

import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

class Settings(BaseModel):
    PROJECT_NAME: str = "GoSafe&Lux"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # Database
    DATABASE_PATH: Path = DATA_DIR / "gosafe_kano.db"
    
    # Open-weight LLM settings (Ollama / llama.cpp / local)
    ENABLE_OLLAMA: bool = os.getenv("ENABLE_OLLAMA", "false").lower() in ("true", "1", "yes")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    DEFAULT_LLM_MODEL: str = os.getenv("DEFAULT_LLM_MODEL", "qwen2.5:3b")
    FALLBACK_LLM_MODEL: str = os.getenv("FALLBACK_LLM_MODEL", "llama3.2:3b")
    LLM_TEMPERATURE: float = 0.15  # Low temperature for strict factual grounding
    LLM_TIMEOUT_SECONDS: float = 25.0
    
    # Speech-to-Text (Whisper)
    WHISPER_MODEL_SIZE: str = os.getenv("WHISPER_MODEL_SIZE", "base")
    WHISPER_LANGUAGE: str = "auto"
    
    # Guardrails
    REQUIRE_RANGE_FARES: bool = True
    ALLOW_UNKNOWN_ROUTE_HALLUCINATION: bool = False
    
settings = Settings()
