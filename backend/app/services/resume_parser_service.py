import time
from app.utils.text_extraction import extract_text
from app.utils.logger import get_logger
from app.services.ai_service import ai_service, AIServiceError

logger = get_logger(__name__)


class ResumeParserService:
    """Handles raw text extraction + structured field parsing for uploaded resumes."""

    async def extract_raw_text(self, file_bytes: bytes, content_type: str) -> str:
        """Extract plain text from a PDF or DOCX file."""
        start = time.perf_counter()
        raw_text = extract_text(file_bytes, content_type)
        elapsed = time.perf_counter() - start
        logger.info("Resume text extraction took %.2fs (%d chars)", elapsed, len(raw_text))

        if not raw_text.strip():
            raise ValueError("Could not extract any text from the uploaded file.")

        return raw_text

    async def parse_structured_fields(self, raw_text: str) -> dict:
        """
        Use the AI service to extract structured fields (education, experience,
        projects, skills, certificates, achievements, links, phone, email) from
        raw resume text.
        """
        prompt = ai_service.load_prompt("resume_parse", raw_text=raw_text)

        try:
            parsed = await ai_service.json_generation(prompt, temperature=0.1, max_tokens=2000)
        except AIServiceError as exc:
            logger.error("Resume field parsing failed: %s", exc)
            raise

        # Defensive defaults in case the model omits a key despite the schema
        defaults = {
            "name": None,
            "email": None,
            "phone": None,
            "links": [],
            "education": [],
            "experience": [],
            "projects": [],
            "skills": [],
            "certificates": [],
            "achievements": [],
        }
        for key, default_value in defaults.items():
            parsed.setdefault(key, default_value)

        return parsed


resume_parser_service = ResumeParserService()