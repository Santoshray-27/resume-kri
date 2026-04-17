"""
Audio Processing Utilities for Speech-to-Text

Provides:
  - Magic byte validation (file signature check)
  - Audio duration check (requires pydub + ffmpeg)
  - Audio format conversion (requires pydub + ffmpeg)
  - Comprehensive audio file integrity checks

Dependencies:
  - pydub: Optional — needed for duration check and conversion
  - ffmpeg: System binary — needed by pydub for non-WAV formats

If pydub/ffmpeg are unavailable, basic validation still works.
Conversion and duration checks are skipped gracefully.
"""

from __future__ import annotations

import io
import struct
from typing import Optional, Tuple

from app.config import settings
from errors.exceptions import SpeechException, SpeechFileTooLargeException
from utils.logger import logger


# ─────────────────────────────────────────────────────────────
# MAGIC BYTE SIGNATURES
# First bytes of each audio format that identify it as genuine
# ─────────────────────────────────────────────────────────────

AUDIO_MAGIC_BYTES = {
    "wav": [
        b"RIFF",  # WAV files start with RIFF
    ],
    "mp3": [
        b"\xff\xfb",   # MPEG Layer 3 frame sync
        b"\xff\xf3",
        b"\xff\xf2",
        b"\xff\xe3",
        b"ID3",        # ID3 tag (common MP3 header)
    ],
    "m4a": [
        b"\x00\x00\x00",  # MP4 container — checked with offset
    ],
    "ogg": [
        b"OggS",  # OGG container signature
    ],
    "flac": [
        b"fLaC",  # FLAC signature
    ],
    "webm": [
        b"\x1a\x45\xdf\xa3",  # EBML header (WebM/MKV)
    ],
}

# Supported format list (cross-check with config)
SUPPORTED_FORMATS = ["wav", "mp3", "m4a", "webm", "ogg", "flac"]


# ─────────────────────────────────────────────────────────────
# PYDUB AVAILABILITY CHECK
# ─────────────────────────────────────────────────────────────

def _check_pydub_available() -> Tuple[bool, str]:
    """
    Check if pydub and ffmpeg are available.
    
    Returns:
        Tuple of (available: bool, reason: str)
    """
    try:
        from pydub import AudioSegment
        from pydub.utils import which

        # Check if ffmpeg binary exists
        ffmpeg_path = which("ffmpeg")
        if not ffmpeg_path:
            return False, "ffmpeg binary not found in PATH"

        return True, "pydub and ffmpeg available"

    except ImportError:
        return False, "pydub package not installed"
    except Exception as e:
        return False, f"pydub check failed: {str(e)}"


# Cache the availability check result
_pydub_available: Optional[bool] = None
_pydub_reason: str = ""


def is_pydub_available() -> bool:
    """Return cached pydub/ffmpeg availability status"""
    global _pydub_available, _pydub_reason

    if _pydub_available is None:
        _pydub_available, _pydub_reason = _check_pydub_available()
        if _pydub_available:
            logger.info("✅ Audio processing: pydub + ffmpeg available")
        else:
            logger.warning(
                f"⚠️ Audio processing: Limited mode — {_pydub_reason}"
            )
            logger.warning(
                "⚠️ Duration checks and format conversion disabled. "
                "See README for ffmpeg installation."
            )

    return _pydub_available


# ─────────────────────────────────────────────────────────────
# MAGIC BYTE VALIDATION
# ─────────────────────────────────────────────────────────────

def validate_magic_bytes(audio_bytes: bytes, claimed_format: str) -> bool:
    """
    Validate audio file by checking its magic bytes (file signature).
    
    This is more reliable than checking file extension alone.
    A file renamed from .mp4 to .wav will fail this check.
    
    Args:
        audio_bytes: Raw file bytes (only first 12 bytes needed)
        claimed_format: The format claimed by file extension
        
    Returns:
        True if magic bytes match claimed format, False otherwise
    """
    if not audio_bytes or len(audio_bytes) < 4:
        return False

    # Get first 12 bytes for inspection
    header = audio_bytes[:12]
    fmt = claimed_format.lower()

    # Special case: WAV
    if fmt == "wav":
        # WAV: starts with RIFF, bytes 8-12 should be WAVE
        if header[:4] == b"RIFF" and header[8:12] == b"WAVE":
            return True
        return False

    # Special case: M4A / AAC in MP4 container
    if fmt == "m4a":
        # MP4/M4A files have 'ftyp' at byte offset 4
        if len(audio_bytes) >= 8 and audio_bytes[4:8] == b"ftyp":
            return True
        # Some M4A files start with moov atom
        if header[4:8] in (b"moov", b"mdat", b"free", b"skip"):
            return True
        return False

    # Other formats: check magic bytes list
    signatures = AUDIO_MAGIC_BYTES.get(fmt, [])
    for sig in signatures:
        if header[:len(sig)] == sig:
            return True

    return False


# ─────────────────────────────────────────────────────────────
# DURATION CHECK
# ─────────────────────────────────────────────────────────────

def get_audio_duration_seconds(
    audio_bytes: bytes,
    audio_format: str,
) -> Optional[float]:
    """
    Get audio duration in seconds using pydub.
    
    Returns None if:
    - pydub/ffmpeg not available
    - Duration cannot be determined
    
    Does NOT raise exceptions — duration check is best-effort.
    
    Args:
        audio_bytes: Raw audio bytes
        audio_format: Format extension (e.g., 'wav')
        
    Returns:
        Duration in seconds, or None if unavailable
    """
    if not is_pydub_available():
        return None

    try:
        from pydub import AudioSegment

        audio_io = io.BytesIO(audio_bytes)

        # Handle format name differences for pydub
        format_map = {
            "m4a": "mp4",    # pydub uses 'mp4' for m4a
            "webm": "webm",
            "ogg": "ogg",
            "flac": "flac",
            "wav": "wav",
            "mp3": "mp3",
        }
        pydub_format = format_map.get(audio_format.lower(), audio_format)

        audio = AudioSegment.from_file(audio_io, format=pydub_format)
        duration_seconds = len(audio) / 1000.0  # pydub uses milliseconds

        return duration_seconds

    except Exception as e:
        logger.warning(f"⚠️ Could not determine audio duration: {e}")
        return None


# ─────────────────────────────────────────────────────────────
# FORMAT CONVERSION
# ─────────────────────────────────────────────────────────────

async def convert_to_wav(
    audio_bytes: bytes,
    source_format: str,
) -> Optional[bytes]:
    """
    Convert audio to WAV format for provider compatibility.
    
    Only used when a provider specifically requires WAV input.
    Returns None if conversion is unavailable.
    
    Args:
        audio_bytes: Source audio bytes
        source_format: Input format extension
        
    Returns:
        WAV bytes, or None if conversion unavailable
    """
    if not is_pydub_available():
        logger.warning(
            "⚠️ Audio conversion unavailable (ffmpeg not installed). "
            "Sending original format to provider."
        )
        return None

    try:
        import asyncio
        from pydub import AudioSegment

        def _convert():
            format_map = {
                "m4a": "mp4",
                "webm": "webm",
                "ogg": "ogg",
                "flac": "flac",
                "wav": "wav",
                "mp3": "mp3",
            }
            pydub_format = format_map.get(source_format.lower(), source_format)

            audio_io = io.BytesIO(audio_bytes)
            audio = AudioSegment.from_file(audio_io, format=pydub_format)

            # Export as WAV
            wav_io = io.BytesIO()
            audio.export(wav_io, format="wav")
            return wav_io.getvalue()

        # Run in thread pool (pydub is sync)
        wav_bytes = await asyncio.to_thread(_convert)
        logger.info(
            f"✅ Converted {source_format.upper()} → WAV "
            f"({len(wav_bytes) / 1024:.1f}KB)"
        )
        return wav_bytes

    except Exception as e:
        logger.warning(f"⚠️ Audio conversion failed: {e}")
        return None


# ─────────────────────────────────────────────────────────────
# NORMALIZE AUDIO
# (Adjust sample rate, channels for provider compatibility)
# ─────────────────────────────────────────────────────────────

async def normalize_audio(
    audio_bytes: bytes,
    audio_format: str,
    target_sample_rate: int = 16000,
    target_channels: int = 1,  # Mono
) -> Tuple[bytes, str]:
    """
    Normalize audio to standard format for speech providers.
    
    Standard requirements for most speech APIs:
    - Sample rate: 16000 Hz
    - Channels: Mono (1)
    - Format: WAV or MP3
    
    Returns original bytes unchanged if normalization unavailable.
    
    Args:
        audio_bytes: Input audio bytes
        audio_format: Input format extension
        target_sample_rate: Target sample rate (default: 16000 Hz)
        target_channels: Target channel count (default: 1 = mono)
        
    Returns:
        Tuple of (normalized_bytes, format) — format may change to 'wav'
    """
    if not is_pydub_available():
        # Return original unchanged
        return audio_bytes, audio_format

    try:
        import asyncio
        from pydub import AudioSegment

        def _normalize():
            format_map = {
                "m4a": "mp4",
                "webm": "webm",
                "ogg": "ogg",
                "flac": "flac",
                "wav": "wav",
                "mp3": "mp3",
            }
            pydub_format = format_map.get(audio_format.lower(), audio_format)

            audio_io = io.BytesIO(audio_bytes)
            audio = AudioSegment.from_file(audio_io, format=pydub_format)

            # Convert to mono if stereo
            if audio.channels > target_channels:
                audio = audio.set_channels(target_channels)

            # Resample if needed
            if audio.frame_rate != target_sample_rate:
                audio = audio.set_frame_rate(target_sample_rate)

            # Export as WAV (universal provider support)
            wav_io = io.BytesIO()
            audio.export(wav_io, format="wav")
            return wav_io.getvalue()

        normalized_bytes = await asyncio.to_thread(_normalize)
        logger.info(
            f"✅ Audio normalized: "
            f"{audio_format.upper()} → WAV, "
            f"{target_sample_rate}Hz, "
            f"{'mono' if target_channels == 1 else 'stereo'}, "
            f"{len(normalized_bytes) / 1024:.1f}KB"
        )
        return normalized_bytes, "wav"

    except Exception as e:
        logger.warning(
            f"⚠️ Audio normalization failed: {e} — "
            "sending original to provider"
        )
        return audio_bytes, audio_format


# ─────────────────────────────────────────────────────────────
# COMPREHENSIVE VALIDATION
# ─────────────────────────────────────────────────────────────

class AudioValidationResult:
    """Result of audio file validation"""

    def __init__(
        self,
        is_valid: bool,
        audio_format: str,
        file_size_bytes: int,
        duration_seconds: Optional[float],
        warnings: list,
        error_message: Optional[str] = None,
    ):
        self.is_valid = is_valid
        self.audio_format = audio_format
        self.file_size_bytes = file_size_bytes
        self.file_size_mb = file_size_bytes / (1024 * 1024)
        self.duration_seconds = duration_seconds
        self.warnings = warnings
        self.error_message = error_message


def validate_audio_file(
    audio_bytes: bytes,
    claimed_format: str,
    filename: str = "",
) -> AudioValidationResult:
    """
    Comprehensive audio file validation.
    
    Checks:
    1. File is not empty
    2. File size within limits
    3. Format is supported
    4. Magic bytes match claimed format
    5. Duration within limits (if pydub available)
    
    Args:
        audio_bytes: Raw file bytes
        claimed_format: Format from file extension/content-type
        filename: Original filename for logging
        
    Returns:
        AudioValidationResult
        
    Raises:
        SpeechFileTooLargeException: If file exceeds size limit
        SpeechException: If file is empty or invalid
        SpeechUnsupportedFormatException: If format not supported
    """
    from errors.exceptions import SpeechUnsupportedFormatException

    warnings = []
    fmt = claimed_format.lower().strip(".")

    # Check 1: Empty file
    if not audio_bytes or len(audio_bytes) == 0:
        raise SpeechException(
            message="Audio file is empty",
            status_code=400,
            retryable=False,
            details={"filename": filename},
        )

    file_size_bytes = len(audio_bytes)

    # Check 2: File size
    max_size_bytes = settings.SPEECH_MAX_FILE_SIZE_MB * 1024 * 1024
    if file_size_bytes > max_size_bytes:
        raise SpeechFileTooLargeException(
            size_mb=file_size_bytes / (1024 * 1024),
            max_size_MB=settings.SPEECH_MAX_FILE_SIZE_MB,
        )

    # Check 3: Supported format
    supported = [
        f.strip().lower()
        for f in settings.SPEECH_SUPPORTED_FORMATS.split(",")
    ]
    if fmt not in supported:
        raise SpeechUnsupportedFormatException(
            format_received=fmt,
            supported_formats=supported,
        )

    # Check 4: Magic byte validation
    magic_valid = validate_magic_bytes(audio_bytes, fmt)
    if not magic_valid:
        logger.warning(
            f"⚠️ Magic byte mismatch for {filename}: "
            f"claimed '{fmt}' but signature doesn't match"
        )
        warnings.append(
            f"File signature doesn't perfectly match '{fmt}' format. "
            "Will attempt transcription anyway."
        )

    # Check 5: Duration (if pydub available)
    duration_seconds = get_audio_duration_seconds(audio_bytes, fmt)

    if duration_seconds is not None:
        logger.info(f"🎵 Audio duration: {duration_seconds:.1f}s")

        if duration_seconds > settings.SPEECH_MAX_DURATION_SECONDS:
            raise SpeechException(
                message=(
                    f"Audio too long: {duration_seconds:.0f}s. "
                    f"Maximum: {settings.SPEECH_MAX_DURATION_SECONDS}s "
                    f"({settings.SPEECH_MAX_DURATION_SECONDS // 60} minutes)"
                ),
                status_code=400,
                retryable=False,
                details={
                    "duration_seconds": round(duration_seconds, 1),
                    "max_duration_seconds": settings.SPEECH_MAX_DURATION_SECONDS,
                },
            )

        if duration_seconds < 0.5:
            warnings.append(
                "Audio is very short (< 0.5 seconds). "
                "Transcription may be empty."
            )
    else:
        if not is_pydub_available():
            warnings.append(
                "Duration check skipped (ffmpeg not installed). "
                "Very long files may fail at the provider."
            )

    return AudioValidationResult(
        is_valid=True,
        audio_format=fmt,
        file_size_bytes=file_size_bytes,
        duration_seconds=duration_seconds,
        warnings=warnings,
    )
