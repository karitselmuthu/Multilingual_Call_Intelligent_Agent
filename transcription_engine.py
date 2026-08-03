"""
Real-time transcription engine using Speechmatics RT SDK
Handles WebSocket streaming and partial/final transcript management
"""

import asyncio
import json
import logging
from typing import Callable, Optional
from pathlib import Path

from speechmatics.models import ConnectionSettings, RecognitionConfig
from speechmatics.client import WebsocketClient

logger = logging.getLogger(__name__)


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
        """Establish WebSocket connection to Speechmatics API"""
        settings = ConnectionSettings(
            api_key=self.api_key,
            app_id="multilingual-call-agent",
        )

        recognition_config = RecognitionConfig(
            language=self.language,
            punctuation_overrides={"."" : ["period"]},
            max_delay=2.0,
        )

        self.client = WebsocketClient(
            settings=settings,
            recognition_config=recognition_config,
        )
        self.is_connected = True
        logger.info(f"Connected to Speechmatics API (Language: {self.language})")

    async def stream_audio_file(self, audio_file_path: str) -> None:
        """
        Stream an audio file for real-time transcription
        
        Args:
            audio_file_path: Path to audio file (WAV, MP3, etc.)
        """
        if not self.client:
            await self.connect()

        try:
            with open(audio_file_path, "rb") as f:
                self.client.send_stream_started()
                
                # Stream audio in chunks
                while True:
                    chunk = f.read(4096)
                    if not chunk:
                        break
                    self.client.send_audio(chunk)

                self.client.send_stream_finished()

                # Process results
                while True:
                    try:
                        result = self.client.get_next_message(timeout=1)
                        self._handle_transcript_message(result)
                    except Exception:
                        break
        except FileNotFoundError:
            logger.error(f"Audio file not found: {audio_file_path}")
        except Exception as e:
            logger.error(f"Error streaming audio: {e}")

    async def stream_audio_buffer(self, audio_bytes: bytes) -> None:
        """
        Stream raw audio bytes for real-time transcription
        
        Args:
            audio_bytes: Raw audio data
        """
        if not self.client:
            await self.connect()

        try:
            self.client.send_stream_started()
            
            # Stream in chunks
            chunk_size = 4096
            for i in range(0, len(audio_bytes), chunk_size):
                chunk = audio_bytes[i : i + chunk_size]
                self.client.send_audio(chunk)
                await asyncio.sleep(0.01)  # Simulate real-time streaming

            self.client.send_stream_finished()

            # Process results
            while True:
                try:
                    result = self.client.get_next_message(timeout=1)
                    self._handle_transcript_message(result)
                except Exception:
                    break
        except Exception as e:
            logger.error(f"Error streaming audio buffer: {e}")

    def _handle_transcript_message(self, message: dict) -> None:
        """Handle incoming transcript messages from Speechmatics"""
        msg_type = message.get("type")

        if msg_type == "RecognitionResult":
            results = message.get("results", [])
            partial_text = ""
            is_final = False

            for result in results:
                if result.get("is_final"):
                    is_final = True
                    self.full_transcript += result.get("transcript", "") + " "
                else:
                    partial_text += result.get("transcript", "")

            current_display = (
                self.full_transcript + partial_text
            ).strip()

            if self.on_transcript_update:
                self.on_transcript_update(current_display, is_final)

        elif msg_type == "EndOfTranscript":
            logger.info("Transcription complete")
            if self.on_transcript_update:
                self.on_transcript_update(self.full_transcript, True)

    def get_transcript(self) -> str:
        """Get the current full transcript"""
        return self.full_transcript.strip()

    async def disconnect(self) -> None:
        """Disconnect from Speechmatics API"""
        if self.client:
            try:
                self.client.close()
                self.is_connected = False
                logger.info("Disconnected from Speechmatics API")
            except Exception as e:
                logger.error(f"Error disconnecting: {e}")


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
