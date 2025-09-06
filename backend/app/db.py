import os
from supabase import create_client, Client
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class SupabaseClient:
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.service_key = os.getenv("SUPABASE_SERVICE_KEY")
        
        if not self.url or not self.service_key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in environment variables")
        
        self.client: Client = create_client(self.url, self.service_key)
    
    def get_client(self) -> Client:
        """Get the Supabase client instance"""
        return self.client
    
    async def test_connection(self) -> bool:
        """Test the database connection"""
        try:
            result = self.client.table("candidates").select("id").limit(1).execute()
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def set_role_context(self, user_id: str, role: str):
        """Set user context for Row Level Security"""
        # This would typically be handled by JWT tokens in a real application
        # For demo purposes, we'll use service key with full access
        pass

# Global instance
supabase_client = SupabaseClient()

def get_supabase() -> Client:
    """Dependency to get Supabase client"""
    return supabase_client.get_client()
