import io
import tempfile
import time
from pathlib import Path

from faster_whisper import WhisperModel
import pyttsx3

from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VoiceService:
    """
    Handles speech-to-text (candidate answers) and text-to-speech
    (interview questions read aloud). Fully local — no cloud APIs.
    """

    def __init__(self):
        self._whisper_model: WhisperModel | None = None

    def _get_whisper_model(self) -> WhisperModel:
        """Lazy-load the Whisper model on first use (avoids slow app startup)."""
        if self._whisper_model is None:
            logger.info(
                "Loading Whisper model '%s' (device=%s, compute_type=%s)...",
                settings.whisper_model_size, settings.whisper_device, settings.whisper_compute_type,
            )
            start = time.perf_counter()
            self._whisper_model = WhisperModel(
                settings.whisper_model_size,
                device=settings.whisper_device,
                compute_type=settings.whisper_compute_type,
            )
            logger.info("Whisper model loaded in %.2fs", time.perf_counter() - start)
        return self._whisper_model

    def transcribe_audio(self, audio_bytes: bytes, filename_hint: str = "audio.webm") -> str:
        """
        Transcribe an audio file's bytes to text using faster-whisper.
        Accepts common formats (webm, wav, mp3, m4a) — ffmpeg handles decoding internally.
        """
        model = self._get_whisper_model()

        # faster-whisper reads from a file path, so write to a temp file first
        suffix = Path(filename_hint).suffix or ".webm"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            start = time.perf_counter()
            segments, info = model.transcribe(tmp_path, beam_size=5)
            text = " ".join(segment.text.strip() for segment in segments)
            elapsed = time.perf_counter() - start

            logger.info(
                "Transcribed %.2fs of audio in %.2fs (detected language: %s, prob: %.2f)",
                info.duration, elapsed, info.language, info.language_probability,
            )
            return text.strip()
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def synthesize_speech(self, text: str) -> bytes:
        """
        Convert text to speech using pyttsx3 (offline, OS-native voices).
        Returns WAV audio bytes.
        """
        engine = pyttsx3.init()
        engine.setProperty("rate", settings.tts_rate)

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            engine.save_to_file(text, tmp_path)
            engine.runAndWait()
            audio_bytes = Path(tmp_path).read_bytes()
            return audio_bytes
        finally:
            Path(tmp_path).unlink(missing_ok=True)


voice_service = VoiceService()