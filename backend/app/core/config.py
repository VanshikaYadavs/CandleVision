"""
Core configuration settings for CandleVision application
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    database_url: str = "sqlite:///./database/candlevision.db"
    
    # Security
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # External API Keys
    alpha_vantage_api_key: str = ""
    yahoo_finance_api_key: str = ""
    
    # AI Models
    cnn_model_path: str = "./ai_models/cnn_pattern_detection.h5"
    lstm_model_path: str = "./ai_models/lstm_price_prediction.h5"
    gru_model_path: str = "./ai_models/gru_sequence_analysis.h5"
    
    # Application
    debug: bool = True
    cors_origins: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    max_requests_per_minute: int = 100
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/candlevision.log"
    
    # Supabase
    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_key: str = os.getenv("SUPABASE_KEY", "")
    
    class Config:
        env_file = ".env"


# Global settings instance
settings = Settings()