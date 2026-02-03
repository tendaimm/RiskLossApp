from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Server Configuration
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DEBUG: bool = True
    
    # Data Configuration
    DATA_PATH: str = "../../notebooks/data"
    PORTFOLIO_FILE: str = "clean_portfolio.csv"
    
    # Monte Carlo Configuration
    DEFAULT_SIMULATIONS: int = 10000
    VAR_CONFIDENCE: float = 0.99
    
    # Cache Configuration
    REDIS_URL: str = "redis://localhost:6379"
    CACHE_TTL: int = 300  # 5 minutes
    
    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    class Config:
        env_file = ".env"

settings = Settings()
