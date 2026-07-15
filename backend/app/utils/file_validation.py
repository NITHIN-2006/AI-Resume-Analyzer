from fastapi import UploadFile, HTTPException, status
from app.core.config import settings

ALLOWED_MIME_TYPES = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
}


async def validate_resume_file(file: UploadFile) -> bytes:
    """
    Validate MIME type and size of an uploaded resume file.
    Returns the file bytes if valid, raises HTTPException otherwise.
    """
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {file.content_type}. Only PDF and DOCX are allowed.",
        )

    contents = await file.read()

    if len(contents) > settings.max_upload_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size is {settings.max_upload_size // (1024*1024)}MB.",
        )

    if len(contents) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")

    # Reset pointer in case caller reads it again
    await file.seek(0)
    return contents


def get_extension(content_type: str) -> str:
    return ALLOWED_MIME_TYPES.get(content_type, "")
ALLOWED_AUDIO_MIME_TYPES = {
    "audio/webm": ".webm",
    "audio/wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/ogg": ".ogg",
}

MAX_AUDIO_SIZE = 10 * 1024 * 1024  # 10MB — a few minutes of speech


async def validate_audio_file(file) -> bytes:
    """Validate MIME type and size of an uploaded audio answer."""
    from fastapi import HTTPException, status

    if file.content_type not in ALLOWED_AUDIO_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported audio type: {file.content_type}",
        )

    contents = await file.read()

    if len(contents) > MAX_AUDIO_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Audio file too large. Max size is {MAX_AUDIO_SIZE // (1024*1024)}MB.",
        )

    if len(contents) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded audio is empty.")

    await file.seek(0)
    return contents