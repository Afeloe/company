import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    UNANSWERED_THRESHOLD_MINUTES: int = int(os.getenv("UNANSWERED_THRESHOLD_MINUTES", "30"))
    
    IG_VERIFY_TOKEN: str = os.getenv("IG_VERIFY_TOKEN", "default_verify_token")
    WA_VERIFY_TOKEN: str = os.getenv("WA_VERIFY_TOKEN", "default_verify_token")

settings = Settings()
