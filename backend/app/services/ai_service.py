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
    Single reusable client for all Groq interactions.
    Every feature (resume analysis, interview questions, evaluations) should
    go through this class instead of calling httpx against Groq directly.
    """

    def __init__(self):
        self.base_url = settings.groq_url
        self.model = settings.groq_model
        self.api_key = settings.groq_api_key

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
        """Send a prompt to Groq and return the raw text response (non-streaming)."""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        last_error: Optional[Exception] = None
        for attempt in range(1, MAX_RETRIES + 2):  # initial try + retries
            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    response = await client.post(self.base_url, json=payload, headers=headers)
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"].strip()
            except (httpx.HTTPError, httpx.TimeoutException) as exc:
                last_error = exc
                logger.exception("Groq generate() attempt %d failed", attempt)
                if attempt <= MAX_RETRIES:
                    await asyncio.sleep(RETRY_BACKOFF_SECONDS * attempt)

        logger.error("Groq generate() failed after %d attempts", MAX_RETRIES + 1)
        raise AIServiceError(f"AI generation failed: {last_error}")

    async def stream(
        self,
        prompt: str,
        temperature: float = DEFAULT_TEMPERATURE,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> AsyncGenerator[str, None]:
        """Stream tokens from Groq as they're generated. Yields text chunks."""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": 800,
            "stream": True,
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                async with client.stream("POST", self.base_url, json=payload, headers=headers) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line or not line.startswith("data: "):
                            continue
                        data_str = line[len("data: "):]
                        if data_str.strip() == "[DONE]":
                            break
                        chunk = json.loads(data_str)
                        delta = chunk["choices"][0]["delta"]
                        text_piece = delta.get("content", "")
                        if text_piece:
                            yield text_piece
        except (httpx.HTTPError, httpx.TimeoutException) as exc:
            logger.error("Groq stream() failed: %s", exc)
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