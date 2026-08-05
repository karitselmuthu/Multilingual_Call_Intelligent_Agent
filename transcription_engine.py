"""
Real-time transcription engine using Speechmatics RT SDK
Handles WebSocket streaming and partial/final transcript management
"""

import asyncio
import logging
from typing import Callable, Optional

from speechmatics.models import (
    AudioSettings,
    ConnectionSettings,
    ServerMessageType,
    TranscriptionConfig,
)
from speechmatics.client import WebsocketClient

logger = logging.getLogger(__name__)

RT_URL = "wss://eu2.rt.speechmatics.com/v2"


class TranscriptionEngine:
    """Manages real-time transcription via Speechmatics WebSocket API"""

    def __init__(
        self,
        api_key: str,
        language: str = "en",
        on_transcript_update: Optional[Callable[[str, bool], None]] = None,
    ):
        """
        Initialize the transcription engine

        Args:
            api_key: Speechmatics API key
            language: Language code (e.g., 'en', 'es', 'fr')
            on_transcript_update: Callback function(transcript_text, is_final)
        """
        self.api_key = api_key
        self.language = language
        self.on_transcript_update = on_transcript_update
        self.client: Optional[WebsocketClient] = None
        self.full_transcript = ""
        self.is_connected = False

    async def connect(self) -> None:
        """Set up the Speechmatics WebSocket client and event handlers"""
        settings = ConnectionSettings(url=RT_URL, auth_token=self.api_key)
        self.client = WebsocketClient(settings)
        self.client.add_event_handler(
            ServerMessageType.AddTranscript, self._on_final_transcript
        )
        self.client.add_event_handler(
            ServerMessageType.AddPartialTranscript, self._on_partial_transcript
        )
        self.is_connected = True
        logger.info(f"Speechmatics client ready (Language: {self.language})")

    async def stream_audio_file(self, audio_file_path: str) -> None:
        """
        Stream an audio file for real-time transcription

        Args:
            audio_file_path: Path to audio file (WAV, MP3, etc.)
        """
        if not self.client:
            await self.connect()

        self.full_transcript = ""

        transcription_config = TranscriptionConfig(
            language=self.language,
            max_delay=2.0,
            enable_partials=True,
        )

        try:
            with open(audio_file_path, "rb") as f:
                await self.client.run(f, transcription_config, AudioSettings())
        except FileNotFoundError:
            logger.error(f"Audio file not found: {audio_file_path}")
        except Exception as e:
            logger.error(f"Error streaming audio: {e}")

    def _on_final_transcript(self, message: dict) -> None:
        self.full_transcript += message.get("metadata", {}).get("transcript", "") + " "
        if self.on_transcript_update:
            self.on_transcript_update(self.full_transcript.strip(), True)

    def _on_partial_transcript(self, message: dict) -> None:
        partial = message.get("metadata", {}).get("transcript", "")
        if self.on_transcript_update:
            self.on_transcript_update((self.full_transcript + partial).strip(), False)

    def get_transcript(self) -> str:
        """Get the current full transcript"""
        return self.full_transcript.strip()

    async def disconnect(self) -> None:
        """Disconnect from Speechmatics API"""
        if self.client:
            self.client.stop()
            self.is_connected = False
            logger.info("Disconnected from Speechmatics API")


async def main():
    """Example usage of TranscriptionEngine"""
    import os

    api_key = os.getenv("SPEECHMATICS_API_KEY")
    if not api_key:
        raise ValueError("SPEECHMATICS_API_KEY not set in environment")

    def on_update(text: str, is_final: bool):
        print(f"[{'FINAL' if is_final else 'PARTIAL'}] {text}")

    engine = TranscriptionEngine(
        api_key=api_key, language="en", on_transcript_update=on_update
    )

    await engine.connect()
    # Replace with actual audio file
    await engine.stream_audio_file("sample_audio.wav")
    await engine.disconnect()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
