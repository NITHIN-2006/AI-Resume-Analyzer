from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, status

from app.auth.dependencies import get_current_user
from app.utils.file_validation import validate_resume_file, get_extension
from app.services.resume_parser_service import resume_parser_service
from app.services.resume_analysis_service import resume_analysis_service
from app.services.ai_service import AIServiceError
from app.database.repositories.resume_repository import ResumeRepository
from app.models.resume_model import ResumeModel
from app.utils.response_builder import success_response, error_response
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """Upload a resume, extract raw text + structured fields, and store it (unanalyzed)."""
    file_bytes = await validate_resume_file(file)

    try:
        raw_text = await resume_parser_service.extract_raw_text(file_bytes, file.content_type)
        parsed_data = await resume_parser_service.parse_structured_fields(raw_text)
    except (ValueError, AIServiceError) as exc:
        logger.error("Resume upload processing failed: %s", exc)
        return error_response("Failed to process resume", errors=str(exc))

    resume_repo = ResumeRepository()
    resume = await resume_repo.create_resume(
        user_id=str(current_user["_id"]),
        filename=file.filename,
        raw_text=raw_text,
        parsed_data=parsed_data,
        job_description="",  # filled in later at /resume/analyze
    )

    return success_response(
        "Resume uploaded and parsed successfully",
        data=ResumeModel.to_public_dict(resume),
    )


@router.post("/analyze")
async def analyze_resume(
    resume_id: str = Form(...),
    job_description: str = Form(...),
    current_user: dict = Depends(get_current_user),
):
    """Run full ATS analysis (grammar/formatting check + deterministic scoring + AI explanation)."""
    resume_repo = ResumeRepository()
    resume = await resume_repo.find_by_id(resume_id)

    if resume is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")

    if resume["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this resume")

    try:
        analysis_result = await resume_analysis_service.analyze(
            raw_text=resume["raw_text"],
            parsed_data=resume["parsed_data"],
            job_description=job_description,
        )
    except AIServiceError as exc:
        logger.error("Resume analysis failed: %s", exc)
        return error_response("Analysis failed, please try again", errors=str(exc))

    updated_resume = await resume_repo.update_analysis_result(resume_id, analysis_result)
    await resume_repo.collection.update_one(
        {"_id": updated_resume["_id"]}, {"$set": {"job_description": job_description}}
    )

    return success_response(
        "Resume analyzed successfully",
        data=ResumeModel.to_public_dict(updated_resume) | {"job_description": job_description},
    )


@router.get("/history")
async def get_resume_history(current_user: dict = Depends(get_current_user)):
    resume_repo = ResumeRepository()
    resumes = await resume_repo.find_by_user(str(current_user["_id"]))
    return success_response(
        "Resume history fetched",
        data=[ResumeModel.to_public_dict(r) for r in resumes],
    )


@router.get("/{resume_id}")
async def get_resume_by_id(resume_id: str, current_user: dict = Depends(get_current_user)):
    resume_repo = ResumeRepository()
    resume = await resume_repo.find_by_id(resume_id)

    if resume is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")

    if resume["user_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this resume")

    return success_response("Resume fetched", data=ResumeModel.to_public_dict(resume))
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
        text = await run_in_threadpool(voice_service.transcribe_audio, audio_bytes, file.filename)
    except Exception as exc:
        logger.error("Transcription failed: %s", exc)
        return error_response("Transcription failed", errors=str(exc))

    return success_response("Audio transcribed", data={"text": text})