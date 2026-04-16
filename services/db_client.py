from supabase import create_client, Client
from core.config import settings

_db_client = None

def get_supabase_client() -> Client:
    global _db_client
    if _db_client is not None:
        return _db_client
        
    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        print("Warning: Supabase credentials are not set. Database operations will fail.")
        return None
        
    _db_client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
    return _db_client
