"""
Abstract base class for all speech-to-text providers.
Concrete implementations added in TASK-012.
"""

from abc import ABC, abstractmethod
from typing import Optional

from models.resume import TranscriptResult


class BaseSpeechProvider(ABC):
    """
    Abstract base for speech-to-text providers.
    
    All providers (Sarvam, Groq Whisper, HuggingFace Whisper) must
    inherit from this class and implement the transcribe method.
    """

    @abstractmethod
    async def transcribe(
        self,
        audio_bytes: bytes,
        audio_format: str,
        language: str = "en-IN",
    ) -> TranscriptResult:
        """
        Transcribe audio bytes to text.
        
        Args:
            audio_bytes: Raw audio file bytes
            audio_format: File extension without dot (e.g., 'wav', 'mp3')
            language: BCP-47 language code (default: 'en-IN')
            
        Returns:
            TranscriptResult with transcript and metadata
            
        Raises:
            NotImplementedError: If subclass does not implement this
            SpeechException: If transcription fails
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement transcribe()"
        )

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider name"""
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement provider_name"
        )
