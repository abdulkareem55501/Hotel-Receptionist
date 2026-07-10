"""
Voice Processing Module

Handles:
- Speech-to-Text conversion (Whisper API)
- Text-to-Speech conversion (Google Cloud TTS)
- Audio file handling
"""

import logging
import io
import os
from typing import Optional, Tuple
import base64

logger = logging.getLogger(__name__)

try:
    from openai import OpenAI
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    logger.warning("OpenAI not installed - speech-to-text disabled")

try:
    from google.cloud import texttospeech
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logger.warning("Google Cloud TTS not installed - text-to-speech disabled")


class VoiceProcessor:
    """Process voice input and output using AI APIs."""

    def __init__(self):
        """Initialize voice processor with API clients."""
        self.whisper_enabled = WHISPER_AVAILABLE and os.environ.get("OPENAI_API_KEY")
        self.tts_enabled = TTS_AVAILABLE and os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

        if self.whisper_enabled:
            self.whisper_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

        if self.tts_enabled:
            self.tts_client = texttospeech.TextToSpeechClient()

        logger.info(f"[VOICE] Speech-to-Text: {'Enabled' if self.whisper_enabled else 'Disabled'}")
        logger.info(f"[VOICE] Text-to-Speech: {'Enabled' if self.tts_enabled else 'Disabled'}")

    async def speech_to_text(self, audio_data: bytes, language: str = "en") -> Optional[str]:
        """
        Convert speech to text using OpenAI Whisper.

        Args:
            audio_data: Audio file bytes (WAV, MP3, etc.)
            language: Language code (default: English)

        Returns:
            Transcribed text or None if disabled/failed
        """
        if not self.whisper_enabled:
            logger.warning("[VOICE] Speech-to-Text disabled - check OPENAI_API_KEY")
            return None

        try:
            # Create file-like object from bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"

            # Call Whisper API
            transcript = self.whisper_client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language
            )

            text = transcript.text.strip()
            logger.info(f"[VOICE] Transcribed: {text[:100]}...")
            return text

        except Exception as e:
            logger.error(f"[VOICE] Speech-to-text error: {e}")
            return None

    async def text_to_speech(
        self,
        text: str,
        voice_name: str = "en-US-Neural2-C",
        audio_format: str = "mp3"
    ) -> Optional[bytes]:
        """
        Convert text to speech using Google Cloud TTS.

        Args:
            text: Text to convert to speech
            voice_name: Google TTS voice name
            audio_format: Output format (mp3, wav, etc.)

        Returns:
            Audio file bytes or None if disabled/failed
        """
        if not self.tts_enabled:
            logger.warning("[VOICE] Text-to-Speech disabled - check GOOGLE_APPLICATION_CREDENTIALS")
            return None

        try:
            # Prepare synthesis input
            synthesis_input = texttospeech.SynthesisInput(text=text)

            # Select voice
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                name=voice_name,
            )

            # Select audio format
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.0,  # Normal speed
                pitch=0.0,  # Normal pitch
            )

            # Perform synthesis
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config
            )

            logger.info(f"[VOICE] Generated audio ({len(response.audio_content)} bytes)")
            return response.audio_content

        except Exception as e:
            logger.error(f"[VOICE] Text-to-speech error: {e}")
            return None


# Global instance
_voice_processor: Optional[VoiceProcessor] = None


def get_voice_processor() -> VoiceProcessor:
    """Get or create voice processor instance."""
    global _voice_processor
    if _voice_processor is None:
        _voice_processor = VoiceProcessor()
    return _voice_processor


async def process_voice_request(
    audio_data: bytes,
    session_id: str,
    chat_handler
) -> Tuple[Optional[str], Optional[bytes]]:
    """
    Process voice input and generate voice response.

    Args:
        audio_data: Input audio bytes
        session_id: Conversation session ID
        chat_handler: Chat processing function

    Returns:
        (transcribed_text, response_audio_bytes)
    """
    processor = get_voice_processor()

    # Step 1: Convert speech to text
    user_text = await processor.speech_to_text(audio_data)
    if not user_text:
        logger.warning("[VOICE] Failed to transcribe audio")
        return None, None

    # Step 2: Process through chat
    try:
        response_text = await chat_handler(user_text, session_id)
    except Exception as e:
        logger.error(f"[VOICE] Chat processing error: {e}")
        return user_text, None

    # Step 3: Convert response to speech
    response_audio = await processor.text_to_speech(response_text)

    return user_text, response_audio
