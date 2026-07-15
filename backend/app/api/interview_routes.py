from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from fastapi.concurrency import run_in_threadpool
import io

from app.auth.dependencies import get_current_user
from app.schemas.interview_schemas import StartInterviewRequest, SubmitAnswerRequest
from app.services.interview_service import interview_service
from app.services.voice_service import voice_service
from app.utils.file_validation import validate_audio_file
from app.database.repositories.interview_repository import InterviewRepository
from app.models.interview_model import InterviewModel
from app.utils.response_builder import success_response, error_response
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/start")
async def start_interview(
    payload: StartInterviewRequest,
    current_user: dict = Depends(get_current_user),
):
    result = await interview_service.start_interview(
        user_id=str(current_user["_id"]),
        job_title=payload.job_title,
        years_of_experience=payload.years_of_experience,
        job_description=payload.job_description,
        difficulty=payload.difficulty,
        total_questions=payload.total_questions,
    )
    return success_response("Interview started", data=result)


@router.post("/answer")
async def submit_answer(
    payload: SubmitAnswerRequest,
    current_user: dict = Depends(get_current_user),
):
    """Submit a text answer. For voice answers, transcribe first via /interview/transcribe, then call this."""
    interview_repo = InterviewRepository()
    interview = await interview_repo.find_by_id(payload.interview_id)

    if interview is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview not found")
    if interview["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this interview")

    try:
        result = await interview_service.submit_answer(payload.interview_id, payload.answer)
    except ValueError as exc:
        return error_response(str(exc))

    return success_response("Answer submitted", data=result)


@router.post("/transcribe")
async def transcribe_answer(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Transcribe a recorded audio answer to text. Does NOT submit it — the frontend
    should call this first, show the transcribed text for confirmation/editing,
    then POST to /interview/answer with the final text.
    """
    audio_bytes = await validate_audio_file(file)

    try:
        # faster-whisper's transcribe() is synchronous/CPU-bound — run off the event loop
        text = await run_in_threadpool(
            lambda: _sync_transcribe(audio_bytes, file.filename)
        )
    except Exception as exc:
        logger.error("Transcription failed: %s", exc)
        return error_response("Transcription failed", errors=str(exc))

    return success_response("Audio transcribed", data={"text": text})


def _sync_transcribe(audio_bytes: bytes, filename: str) -> str:
    """Thin sync wrapper since transcribe_audio is defined async but does blocking work internally."""
    import asyncio
    return asyncio.run(voice_service.transcribe_audio(audio_bytes, filename))


@router.post("/speak")
async def speak_text(
    text: str,
    current_user: dict = Depends(get_current_user),
):
    """Convert interview question text to speech audio (WAV) for the frontend to play."""
    try:
        audio_bytes = await run_in_threadpool(voice_service.synthesize_speech, text)
    except Exception as exc:
        logger.error("Speech synthesis failed: %s", exc)
        raise HTTPException(status_code=500, detail="Speech synthesis failed")

    return StreamingResponse(io.BytesIO(audio_bytes), media_type="audio/wav")


@router.get("/history")
async def get_interview_history(current_user: dict = Depends(get_current_user)):
    interview_repo = InterviewRepository()
    interviews = await interview_repo.find_by_user(str(current_user["_id"]))
    return success_response(
        "Interview history fetched",
        data=[InterviewModel.to_public_dict(i) for i in interviews],
    )


@router.get("/{interview_id}")
async def get_interview_by_id(interview_id: str, current_user: dict = Depends(get_current_user)):
    interview_repo = InterviewRepository()
    interview = await interview_repo.find_by_id(interview_id)

    if interview is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview not found")
    if interview["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this interview")

    return success_response("Interview fetched", data=InterviewModel.to_public_dict(interview))