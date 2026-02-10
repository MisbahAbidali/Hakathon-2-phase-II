"""Configuration management for the application.

Loads and validates environment variables with clear error messages.
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

    # Authentication Configuration
    BETTER_AUTH_SECRET: str = os.getenv("BETTER_AUTH_SECRET", "")
    JWT_ALGORITHM: str = "HS256"

    # CORS Configuration
    CORS_ORIGINS: List[str] = os.getenv("CORS_ORIGINS", "").split(",")

    # Application Settings
    APP_ENV: str = os.getenv("APP_ENV", "development")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls) -> None:
        """Validate that all required environment variables are set.

        Raises:
            ValueError: If any required environment variable is missing.
        """
        required_vars = {
            "DATABASE_URL": cls.DATABASE_URL,
            "BETTER_AUTH_SECRET": cls.BETTER_AUTH_SECRET,
        }

        missing_vars = [name for name, value in required_vars.items() if not value]

        if missing_vars:
            error_msg = (
                f"Missing required environment variables: {', '.join(missing_vars)}\n"
                f"Please create a .env file based on .env.example and set all required values."
            )
            raise ValueError(error_msg)

        # Validate DATABASE_URL format (allow postgresql:// or sqlite:// for testing)
        valid_prefixes = ("postgresql://", "sqlite://")
        if not cls.DATABASE_URL.startswith(valid_prefixes):
            raise ValueError(
                "DATABASE_URL must start with 'postgresql://' or 'sqlite://'. "
                "Example: postgresql://user:password@host.neon.tech/dbname?sslmode=require"
            )

        # Validate CORS_ORIGINS
        if not cls.CORS_ORIGINS or cls.CORS_ORIGINS == [""]:
            raise ValueError(
                "CORS_ORIGINS must be set to at least one origin. "
                "Example: http://localhost:3000"
            )


# Validate configuration on module import
Config.validate()


# Expose configuration instance
config = Config()
