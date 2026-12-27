"""
Filename: config.py
Purpose: Application configuration - loads environment variables from .env file.
         Contains database credentials, API keys, and other sensitive settings.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    Values are read from the .env file in the backend directory.
    """
    
    # PostgreSQL database connection URL
    # Format: postgresql://username:password@host:port/database_name
    database_url: str
    
    # Redis URL for caching (optional, for future use)
    redis_url: str
    
    # Secret key for JWT token signing
    secret_key: str
    
    # Razorpay payment gateway credentials
    razorpay_key: str
    razorpay_secret: str
    
    # Google Maps API key for location services
    google_maps_api_key: str

    # Load settings from .env file
    model_config = SettingsConfigDict(env_file=".env")


# Global settings instance - import this in other modules
settings = Settings()
