import json
import asyncio
from pathlib import Path
from typing import Optional, AsyncGenerator

import httpx

from app.core.config import settings
from app.core.constants import (
    DEFAULT_TEMPERATURE,
    DEFAULT_TIMEOUT_SECONDS,
    MAX_RETRIES,
    RETRY_BACKOFF_SECONDS,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


class AIServiceError(Exception):
    """Raised when the AI service fails after retries."""


class AIService:
    """
    Single reusable client for all Ollama interactions.
    Every feature (resume analysis, interview questions, evaluations) should
    go through this class instead of calling httpx against Ollama directly.
    """

    def __init__(self):
        self.base_url = settings.ollama_url
        self.model = settings.ollama_model

    @staticmethod
    def load_prompt(template_name: str, **kwargs) -> str:
        """
        Load a .txt prompt template from app/prompts/ and fill in placeholders.
        Example: AIService.load_prompt("resume_analysis", resume_text=..., job_description=...)
        """
        path = PROMPTS_DIR / f"{template_name}.txt"
        if not path.exists():
            raise FileNotFoundError(f"Prompt template not found: {path}")
        template = path.read_text(encoding="utf-8")
        return template.format(**kwargs)

    async def generate(
        self,
        prompt: str,
        temperature: float = DEFAULT_TEMPERATURE,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        max_tokens: int = 800,
    ) -> str:
        """Send a prompt to Ollama and return the raw text response (non-streaming)."""
        payload = {
    "model": self.model,
    "prompt": prompt,
    "stream": False,
    "options": {
        "temperature": temperature,
        "num_predict": max_tokens,
    },
}

        last_error: Optional[Exception] = None
        for attempt in range(1, MAX_RETRIES + 2):  # initial try + retries
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    print("URL:", self.base_url)
                    print("Payload:", payload)      
                    response = await client.post(self.base_url, json=payload)
                    response.raise_for_status()
                    data = response.json()
                    return data.get("response", "").strip()
            except (httpx.HTTPError, httpx.TimeoutException) as exc:
                last_error = exc
                logger.exception("Ollama generate() attempt %d failed", attempt)
                if attempt <= MAX_RETRIES:
                    await asyncio.sleep(RETRY_BACKOFF_SECONDS * attempt)

        logger.error("Ollama generate() failed after %d attempts", MAX_RETRIES + 1)
        raise AIServiceError(f"AI generation failed: {last_error}")

    async def stream(
        self,
        prompt: str,
        temperature: float = DEFAULT_TEMPERATURE,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> AsyncGenerator[str, None]:
        """Stream tokens from Ollama as they're generated. Yields text chunks."""
        payload = {
    "model": self.model,
    "prompt": prompt,
    "stream": False,
    "options": {
        "temperature": temperature,
        "num_predict": 800,
    },
}

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream("POST", self.base_url, json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        chunk = json.loads(line)
                        text_piece = chunk.get("response", "")
                        if text_piece:
                            yield text_piece
                        if chunk.get("done"):
                            break
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            logger.error("Ollama stream() failed: %s", exc)
            raise AIServiceError(f"AI streaming failed: {exc}")

    async def json_generation(
        self,
        prompt: str,
        temperature: float = DEFAULT_TEMPERATURE,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        max_json_retries: int = 2,
        max_tokens: int = 800,
    ) -> dict:
        """
        Generate a response and parse it as JSON. If the model wraps output in
        markdown fences or adds stray text, this strips that and retries parsing
        before giving up.
        """
        last_error: Optional[Exception] = None

        for attempt in range(1, max_json_retries + 2):
            raw = await self.generate(prompt, temperature=temperature, timeout=timeout, max_tokens=max_tokens)
            cleaned = self._strip_json_fences(raw)

            try:
                return json.loads(cleaned)
            except json.JSONDecodeError as exc:
                last_error = exc
                logger.warning(
                    "json_generation() attempt %d produced invalid JSON: %s", attempt, exc
                )
                if attempt <= max_json_retries:
                    # Nudge the model harder on retry
                    prompt = (
                        prompt
                        + "\n\nIMPORTANT: Your previous response was not valid JSON. "
                        "Respond with ONLY the JSON object, no markdown, no explanation."
                    )

        logger.error("json_generation() failed after %d attempts", max_json_retries + 1)
        raise AIServiceError(f"AI did not return valid JSON: {last_error}")

    @staticmethod
    def _strip_json_fences(text: str) -> str:
        """Remove ```json ... ``` or ``` ... ``` fences if the model added them."""
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            lines = lines[1:]  # drop opening fence
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]  # drop closing fence
            text = "\n".join(lines).strip()
        return text


# Single shared instance — import this, don't instantiate AIService() elsewhere
ai_service = AIService()