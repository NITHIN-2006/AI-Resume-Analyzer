from fastapi import APIRouter, UploadFile, File, Depends, HTTPException

from app.auth.dependencies import get_current_user
from app.utils.file_validation import validate_resume_file
from app.services.agent_service import agent_service, AgentServiceError
from app.utils.response_builder import success_response, error_response
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/trigger")
async def trigger_agent(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    file_bytes = await file.read()
    try:
        await agent_service.trigger_job_discovery(
            str(current_user["_id"]),
            file_bytes,
            file.filename,
            file.content_type,
        )
    except AgentServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return success_response("Agent triggered", data={"status": "triggered"})


@router.post("/notify")
async def trigger_notification(current_user=Depends(get_current_user)):
    """Manually trigger a job-match digest email for the current user."""
    try:
        await agent_service.trigger_job_notification(str(current_user["_id"]))
    except AgentServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return success_response("Digest triggered", data={"status": "triggered"})


@router.get("/jobs/{user_id}")
async def get_jobs(user_id: str, current_user: dict = Depends(get_current_user)):
    """Fetch jobs the agent has found for the candidate linked to this app user."""
    jobs = await agent_service.get_matched_jobs(user_id)
    return success_response("Jobs fetched", data=jobs)