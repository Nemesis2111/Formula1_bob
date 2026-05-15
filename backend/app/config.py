"""
Configuration management for the F1 Race Operations Platform.
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "F1 Race Operations Platform"
    app_version: str = "1.0.0"
    debug: bool = True
    environment: str = "development"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Database
    database_url: str = "sqlite+aiosqlite:///./race_operations.db"
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # CORS
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Telemetry Simulation
    telemetry_update_interval: float = 1.0
    race_laps: int = 50
    simulation_speed: float = 1.0
    
    # IBM Bob Integration
    bob_api_enabled: bool = True
    bob_api_endpoint: str = "http://localhost:8080/api"
    
    # ICA Workflow
    ica_enabled: bool = True
    workflow_approval_timeout: int = 300
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/race_operations.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

# Made with Bob
