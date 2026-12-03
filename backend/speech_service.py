"""Speech-to-Text (STT) Service with Whisper support and Hausa fallback handling."""

import os
from typing import Any, Dict, Optional
from pathlib import Path
from backend.config import settings
from backend.prompts import detect_language

class SpeechService:
    def __init__(self):
        self.model = None
        self._whisper_available = None

    def _ensure_whisper_loaded(self) -> bool:
        """Attempt to lazily load faster-whisper or openai-whisper if installed and model cached."""
        if self._whisper_available is not None:
            return self._whisper_available

        try:
            from faster_whisper import WhisperModel
            self.model = WhisperModel(settings.WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")
            self._whisper_available = True
        except Exception:
            try:
                import whisper
                self.model = whisper.load_model(settings.WHISPER_MODEL_SIZE)
                self._whisper_available = True
            except Exception:
                self._whisper_available = False
        return self._whisper_available

    async def transcribe_audio(
        self,
        audio_file_path: Path,
        language_hint: Optional[str] = None
    ) -> Dict[str, Any]:
        """Transcribe an audio file into text.
        
        Note on Hausa accuracy: Standard Whisper models can have lower acoustic 
        coverage on fast conversational northern Nigerian Hausa dialects and code-switching.
        The UI provides text editing so the user can verify or correct the voice transcription.
        """
        available = self._ensure_whisper_loaded()
        if not available or self.model is None:
            # Fallback when running on minimal hardware without compiled Whisper binaries
            return {
                "transcription": "",
                "language": "english",
                "engine": "web_speech_or_text_fallback",
                "accuracy_note": "Local Whisper binary not loaded; please use browser Web Speech API or type your query in the chat.",
                "success": False
            }

        try:
            # Transcribe with language prompt conditioning
            prompt = "Ina son zuwa kasuwa, nawa ne kudin mota daga Sabon Gari zuwa BUK ko Unguwa Uku?"
            if hasattr(self.model, "transcribe"):
                # Check whether it's faster-whisper or standard whisper
                if "faster_whisper" in str(type(self.model)):
                    segments, info = self.model.transcribe(
                        str(audio_file_path),
                        initial_prompt=prompt,
                        language=language_hint if language_hint in ["ha", "en"] else None
                    )
                    text = " ".join([seg.text for seg in segments]).strip()
                    detected = info.language if info else "en"
                else:
                    result = self.model.transcribe(
                        str(audio_file_path),
                        initial_prompt=prompt,
                        language=language_hint if language_hint in ["ha", "en"] else None
                    )
                    text = result.get("text", "").strip()
                    detected = result.get("language", "en")

                lang = "hausa" if detected in ["ha", "hausa"] else detect_language(text)
                return {
                    "transcription": text,
                    "language": lang,
                    "engine": "whisper",
                    "accuracy_note": "Acoustic transcription complete. You may edit the text if any local landmark was misheard.",
                    "success": True
                }
        except Exception as e:
            return {
                "transcription": "",
                "language": "english",
                "engine": "error_fallback",
                "error": str(e),
                "accuracy_note": "Failed to process audio stream. Please type your query in the text box.",
                "success": False
            }

speech_service = SpeechService()

