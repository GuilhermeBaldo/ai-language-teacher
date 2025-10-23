"""Supabase client adapter for database operations."""

from typing import Any

import structlog
from supabase import Client, create_client

from app.config import settings

logger = structlog.get_logger()


class SupabaseAdapter:
    """Adapter for Supabase database operations."""

    def __init__(self):
        """Initialize the Supabase client."""
        if not settings.supabase_url or not settings.supabase_key:
            raise ValueError("Supabase URL and key must be provided")

        self.client: Client = create_client(
            settings.supabase_url, settings.supabase_key
        )
        self._service_client: Client | None = None

    @property
    def service_client(self) -> Client:
        """Get service role client for admin operations."""
        if self._service_client is None:
            if not settings.supabase_service_role_key:
                raise ValueError("Service role key required for admin operations")
            self._service_client = create_client(
                settings.supabase_url, settings.supabase_service_role_key
            )
        return self._service_client

    async def health_check(self) -> dict[str, Any]:
        """Check if Supabase connection is healthy."""
        try:
            # Simple query to test connection
            self.client.table("_health_check").select("*").limit(1).execute()
            return {"status": "ok", "service": "supabase", "connected": True}
        except Exception as e:
            return {
                "status": "error",
                "service": "supabase",
                "connected": False,
                "error": str(e),
            }

    async def create_user(self, user_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new user in the database."""
        try:
            result = self.client.table("users").insert(user_data).execute()
            return {"success": True, "data": result.data[0] if result.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_user(self, user_id: str) -> dict[str, Any] | None:
        """Get user by ID."""
        try:
            result = self.client.table("users").select("*").eq("id", user_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error("Error getting user", user_id=user_id, error=str(e))
            return None

    async def update_user(
        self, user_id: str, update_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Update user data."""
        try:
            result = (
                self.client.table("users")
                .update(update_data)
                .eq("id", user_id)
                .execute()
            )
            return {"success": True, "data": result.data[0] if result.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def create_lesson(self, lesson_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new lesson."""
        try:
            result = self.client.table("lessons").insert(lesson_data).execute()
            return {"success": True, "data": result.data[0] if result.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_lessons(self, user_id: str, limit: int = 10) -> list[dict[str, Any]]:
        """Get lessons for a user."""
        try:
            result = (
                self.client.table("lessons")
                .select("*")
                .eq("user_id", user_id)
                .limit(limit)
                .execute()
            )
            return result.data or []
        except Exception as e:
            logger.error(
                "Error getting lessons for user", user_id=user_id, error=str(e)
            )
            return []

    async def create_progress(self, progress_data: dict[str, Any]) -> dict[str, Any]:
        """Create or update user progress."""
        try:
            result = self.client.table("user_progress").upsert(progress_data).execute()
            return {"success": True, "data": result.data[0] if result.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_progress(self, user_id: str, lesson_id: str) -> dict[str, Any] | None:
        """Get user progress for a specific lesson."""
        try:
            result = (
                self.client.table("user_progress")
                .select("*")
                .eq("user_id", user_id)
                .eq("lesson_id", lesson_id)
                .execute()
            )
            return result.data[0] if result.data else None
        except Exception as e:
            logger.error(
                "Error getting progress",
                user_id=user_id,
                lesson_id=lesson_id,
                error=str(e),
            )
            return None

    async def create_vector_embedding(
        self, embedding_data: dict[str, Any]
    ) -> dict[str, Any]:
        """Create a vector embedding in the database."""
        try:
            result = self.client.table("embeddings").insert(embedding_data).execute()
            return {"success": True, "data": result.data[0] if result.data else None}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def search_embeddings(
        self, query_vector: list[float], limit: int = 5
    ) -> list[dict[str, Any]]:
        """Search for similar embeddings using vector similarity."""
        try:
            # This would use Supabase's vector search capabilities
            # For now, we'll do a simple select - in production you'd use the vector search
            result = self.client.table("embeddings").select("*").limit(limit).execute()
            return result.data or []
        except Exception as e:
            logger.error("Error searching embeddings", error=str(e))
            return []

    async def close(self):
        """Close the Supabase client connections."""
        # Supabase client doesn't need explicit closing
        pass


# Global instance - will be initialized when first accessed
_supabase_adapter = None


def get_supabase_adapter():
    """Get or create the Supabase adapter instance."""
    global _supabase_adapter
    if _supabase_adapter is None:
        _supabase_adapter = SupabaseAdapter()
    return _supabase_adapter
