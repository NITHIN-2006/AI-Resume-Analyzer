import httpx

from app.core.config import settings
from app.core.constants import DEFAULT_TIMEOUT_SECONDS
from app.database.careerpilot_client import get_careerpilot_database
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AgentServiceError(Exception):
    """Raised when the CareerPilot agent integration fails."""


class AgentService:
    async def trigger_job_discovery(
        self, user_id: str, file_bytes: bytes, filename: str, content_type: str
    ) -> None:
        files = {"data0": (filename, file_bytes, content_type)}
        data = {"user_id": user_id}
        try:
            async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT_SECONDS) as client:
                response = await client.post(settings.n8n_webhook_url, data=data, files=files)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.error("Failed to trigger CareerPilot agent: %s", exc)
            raise AgentServiceError(f"Agent trigger failed: {exc}")

    async def trigger_job_notification(self, user_id: str) -> None:
        """Manually trigger the digest email for this user via Workflow 3's webhook."""
        try:
            async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT_SECONDS) as client:
                response = await client.post(
                    settings.n8n_notify_webhook_url,
                    data={"user_id": user_id},
                )
                response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.error("Failed to trigger job notification: %s", exc)
            raise AgentServiceError(f"Notification trigger failed: {exc}")

    async def get_matched_jobs(self, user_id: str) -> list[dict]:
        """Find the candidate linked to this app user, then return their matched jobs."""
        db = get_careerpilot_database()

        candidate = await db["candidates"].find_one({"app_user_id": user_id})
        if not candidate:
            logger.info("No candidate found for app_user_id=%s", user_id)
            return []

        cursor = db["jobs"].find({"candidate_id": str(candidate["_id"])})
        jobs = await cursor.to_list(length=100)
        for job in jobs:
            job["_id"] = str(job["_id"])
        logger.info("Found %d jobs for app_user_id=%s", len(jobs), user_id)
        return jobs


agent_service = AgentService()