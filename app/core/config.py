import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application settings loaded from environment variables."""
    
    # Environment
    NODE_ENV: str = os.getenv("NODE_ENV", "development")
    PORT: int = int(os.getenv("PORT", "3000"))
    
    # JWT Configuration
    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    REFRESH_TOKEN_SECRET: str = os.getenv("REFRESH_TOKEN_SECRET", "")
    JWT_EXPIRATION: str = os.getenv("JWT_EXPIRATION", "30m")
    REFRESH_TOKEN_EXPIRATION: str = os.getenv("REFRESH_TOKEN_EXPIRATION", "1d")
    
    # CORS Configuration
    CORS_ORIGIN: str = os.getenv("CORS_ORIGIN", "http://localhost:3000")
    
    # Database Configuration
    DB_PATH: str = os.getenv("DB_PATH", "database.db")
    
    def validate(self) -> None:
        """Validate that required environment variables are set."""
        if not self.JWT_SECRET:
            raise ValueError("JWT_SECRET is required")
        if not self.REFRESH_TOKEN_SECRET:
            raise ValueError("REFRESH_TOKEN_SECRET is required")
    
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.NODE_ENV == "production"


settings = Settings()


def validate_settings() -> None:
    """Validate settings on application startup."""
    try:
        settings.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("Please set the required environment variables in .env file")
        raise
