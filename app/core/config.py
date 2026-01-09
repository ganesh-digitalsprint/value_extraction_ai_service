import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Application configuration settings"""
    
    # Gemini API Configuration
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    
    # Feature flags
    USE_AI_REASONING: bool = os.getenv("USE_AI_REASONING", "true").lower() == "true"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required settings are present"""
        if cls.USE_AI_REASONING and not cls.GEMINI_API_KEY:
            print("⚠️  WARNING: GEMINI_API_KEY not set. AI reasoning will be disabled.")
            return False
        return True

# Create singleton instance
settings = Settings()
settings.validate()
