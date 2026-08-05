"""
Gradio UI for the Indian Language Translation Agent
Real-time display of transcription, translations, sentiment, and summary
"""

import asyncio
import logging
import os
from pathlib import Path
from typing import Optional, Tuple
import json

import gradio as gr
from dotenv import load_dotenv

from transcription_engine import TranscriptionEngine
from translation_engine import TranslationEngine
from analysis_engine import AnalysisEngine, Sentiment

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# Configuration
SPEECHMATICS_API_KEY = os.getenv("SPEECHMATICS_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
SUPPORTED_LANGUAGES = {
    "en": "🇮🇳 English",
    "hi": "🇮🇳 Hindi",
    "ta": "🇮🇳 Tamil",
    "te": "🇮🇳 Telugu",
    "kn": "🇮🇳 Kannada",
    "ml": "🇮🇳 Malayalam",
    "mr": "🇮🇳 Marathi",
    "gu": "🇮🇳 Gujarati",
    "bn": "🇮🇳 Bengali",
    "pa": "🇮🇳 Punjabi",
}


class CallIntelligenceAgent:
    """Orchestrates transcription, translation, and analysis"""

    def __init__(self):
        self.transcription_engine: Optional[TranscriptionEngine] = None
        self.translation_engine: Optional[TranslationEngine] = None
        self.analysis_engine: Optional[AnalysisEngine] = None
        self.is_processing = False
        self.current_transcript = ""
        self.translations = {
            "hi": "",
            "ta": "",
            "te": "",
            "kn": "",
            "ml": "",
            "mr": "",
            "gu": "",
            "bn": "",
            "pa": "",
        }
        self.current_analysis = {
            "sentiment": Sentiment.NEUTRAL,
            "confidence": 0.0,
            "emotion": "neutral",
            "summary": "Waiting for input...",
        }

    def initialize(self, source_language: str) -> str:
        """Initialize all engines"""
        try:
            if not SPEECHMATICS_API_KEY or not GOOGLE_API_KEY:
                return "❌ Error: Missing API keys. Set SPEECHMATICS_API_KEY and GOOGLE_API_KEY environment variables."

            self.transcription_engine = TranscriptionEngine(
                api_key=SPEECHMATICS_API_KEY,
                language=source_language,
                on_transcript_update=self._on_transcript_update,
            )
            self.translation_engine = TranslationEngine(
                api_key=GOOGLE_API_KEY
            )
            self.analysis_engine = AnalysisEngine(api_key=GOOGLE_API_KEY)

            return f"✅ Ready to transcribe in {SUPPORTED_LANGUAGES.get(source_language, source_language)}"
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            return f"❌ Error initializing engines: {str(e)}"

    def _on_transcript_update(self, text: str, is_final: bool) -> None:
        """Callback for transcript updates from Speechmatics"""
        self.current_transcript = text
        logger.info(
            f"[{'FINAL' if is_final else 'PARTIAL'}] {text[:80]}..."
        )

    async def process_audio_file(
        self, audio_file_path: str, source_language: str
    ) -> Tuple:
        """
        Process an audio file end-to-end
        
        Returns:
            Tuple of (status, transcript, hindi, tamil, telugu, kannada, malayalam, 
                     marathi, gujarati, bengali, punjabi, emotion_badge, summary)
        """
        if not self.transcription_engine:
            self.initialize(source_language)

        self.is_processing = True
        self.current_transcript = ""
        self.translations = {
            "hi": "",
            "ta": "",
            "te": "",
            "kn": "",
            "ml": "",
            "mr": "",
            "gu": "",
            "bn": "",
            "pa": "",
        }

        try:
            # Transcribe
            status = "🔄 Transcribing audio..."
            yield (
                status,
                "Processing...",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                self._get_emotion_badge(),
                "Transcribing...",
            )

            await asyncio.sleep(1)  # Simulate async processing
            await self.transcription_engine.stream_audio_file(audio_file_path)

            if not self.current_transcript:
                yield (
                    "❌ No speech detected",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    self._get_emotion_badge(),
                    "No content",
                )
                return

            # Translate
            status = "🔄 Translating to Indian languages..."
            yield (
                status,
                self.current_transcript,
                "Translating...",
                "Translating...",
                "Translating...",
                "Translating...",
                "Translating...",
                "Translating...",
                "Translating...",
                "Translating...",
                "Translating...",
                self._get_emotion_badge(),
                "Analyzing...",
            )

            self.translations = await self.translation_engine.translate_text(
                self.current_transcript
            )

            # Analyze
            status = "🔄 Analyzing sentiment and generating summary..."
            yield (
                status,
                self.current_transcript,
                self.translations.get("hi", ""),
                self.translations.get("ta", ""),
                self.translations.get("te", ""),
                self.translations.get("kn", ""),
                self.translations.get("ml", ""),
                self.translations.get("mr", ""),
                self.translations.get("gu", ""),
                self.translations.get("bn", ""),
                self.translations.get("pa", ""),
                self._get_emotion_badge(),
                "Generating summary...",
            )

            self.current_analysis = (
                await self.analysis_engine.analyze_rolling_transcript(
                    self.current_transcript
                )
            )

            status = "✅ Processing complete!"

            yield (
                status,
                self.current_transcript,
                self.translations.get("hi", ""),
                self.translations.get("ta", ""),
                self.translations.get("te", ""),
                self.translations.get("kn", ""),
                self.translations.get("ml", ""),
                self.translations.get("mr", ""),
                self.translations.get("gu", ""),
                self.translations.get("bn", ""),
                self.translations.get("pa", ""),
                self._get_emotion_badge(),
                self.current_analysis["summary"],
            )

        except FileNotFoundError:
            status = f"❌ File not found: {audio_file_path}"
        except Exception as e:
            logger.error(f"Processing error: {e}")
            status = f"❌ Error: {str(e)}"
        finally:
            self.is_processing = False

        yield (
            status,
            self.current_transcript,
            self.translations.get("hi", ""),
            self.translations.get("ta", ""),
            self.translations.get("te", ""),
            self.translations.get("kn", ""),
            self.translations.get("ml", ""),
            self.translations.get("mr", ""),
            self.translations.get("gu", ""),
            self.translations.get("bn", ""),
            self.translations.get("pa", ""),
            self._get_emotion_badge(),
            self.current_analysis["summary"],
        )

    async def play_translation(
        self, lang_code: str, gender: str = "female"
    ) -> Optional[str]:
        """Synthesize speech for a translated language and return the audio file path"""
        text = self.translations.get(lang_code, "")
        if not text or not self.translation_engine:
            return None
        return await self.translation_engine.text_to_speech(
            text, lang_code, gender
        )

    def _get_emotion_badge(self) -> str:
        """Generate HTML for sentiment emotion badge"""
        analysis = self.current_analysis
        sentiment = analysis.get("sentiment", Sentiment.NEUTRAL)
        emotion = analysis.get("emotion", "neutral").upper()
        confidence = analysis.get("confidence", 0.0)

        color = {
            Sentiment.POSITIVE: "#22c55e",
            Sentiment.NEGATIVE: "#ef4444",
            Sentiment.NEUTRAL: "#94a3b8",
            Sentiment.MIXED: "#f97316",
        }.get(sentiment, "#94a3b8")

        return f"""
        <div style="
            display: flex;
            gap: 10px;
            align-items: center;
            justify-content: center;
            margin: 10px 0;
        ">
            <div style="
                background-color: {color};
                color: white;
                padding: 10px 20px;
                border-radius: 20px;
                font-weight: bold;
                font-size: 16px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            ">
                {emotion}
            </div>
            <span style="color: #666; font-size: 14px;">
                Confidence: {confidence:.0%}
            </span>
        </div>
        """


def create_ui():
    """Create the Gradio interface"""
    agent = CallIntelligenceAgent()

    with gr.Blocks(
        title="Indian Language Translation Agent",
        theme=gr.themes.Soft(),
    ) as interface:
        gr.Markdown("# 🇮🇳 Indian Language Translation Agent")
        gr.Markdown(
            "Real-time transcription and translation to 9 Indian languages"
        )

        with gr.Row():
            source_language = gr.Dropdown(
                choices=list(SUPPORTED_LANGUAGES.values()),
                value="🇮🇳 English",
                label="Source Language",
                scale=1,
            )
            init_button = gr.Button("Initialize", scale=1)

        init_status = gr.Textbox(
            label="Status", interactive=False, value="Not initialized"
        )

        def initialize(lang_display):
            lang_code = list(SUPPORTED_LANGUAGES.keys())[
                list(SUPPORTED_LANGUAGES.values()).index(lang_display)
            ]
            return agent.initialize(lang_code)

        init_button.click(
            initialize, inputs=[source_language], outputs=[init_status]
        )

        gr.Markdown("## 📤 Upload Audio")
        with gr.Row():
            audio_input = gr.Audio(
                label="Upload Audio File", type="filepath"
            )
            process_button = gr.Button("Process", scale=1, variant="primary")

        # Main output area
        gr.Markdown("## 📊 Real-Time Analysis")

        with gr.Row():
            process_status = gr.Textbox(
                label="Processing Status",
                interactive=False,
                value="Ready",
            )

        # Transcript panel
        with gr.Row():
            transcript_display = gr.Textbox(
                label="📝 Transcript (Original)",
                lines=5,
                interactive=False,
                value="Transcription will appear here...",
            )

        # Translation panels
        gr.Markdown("### 🇮🇳 Indian Language Translations")

        voice_gender = gr.Radio(
            choices=["female", "male"],
            value="female",
            label="🎙️ Voice",
        )

        LANGUAGE_PANELS = [
            ("hi", "🇮🇳 Hindi (हिंदी)"),
            ("ta", "🇮🇳 Tamil (தமிழ்)"),
            ("te", "🇮🇳 Telugu (తెలుగు)"),
            ("kn", "🇮🇳 Kannada (ಕನ್ನಡ)"),
            ("ml", "🇮🇳 Malayalam (മലയാളం)"),
            ("mr", "🇮🇳 Marathi (मराठी)"),
            ("gu", "🇮🇳 Gujarati (ગુજરાતી)"),
            ("bn", "🇮🇳 Bengali (বাঙ্গালি)"),
            ("pa", "🇮🇳 Punjabi (ਪੰਜਾਬੀ)"),
        ]

        translation_displays = {}
        translation_audio_players = {}
        translation_play_buttons = {}

        for i in range(0, len(LANGUAGE_PANELS), 2):
            with gr.Row():
                for lang_code, label in LANGUAGE_PANELS[i : i + 2]:
                    with gr.Column():
                        translation_displays[lang_code] = gr.Textbox(
                            label=label, lines=4, interactive=False, value=""
                        )
                        translation_play_buttons[lang_code] = gr.Button(
                            "🔊 Play", size="sm"
                        )
                        translation_audio_players[lang_code] = gr.Audio(
                            label=f"{label} Audio",
                            interactive=False,
                            show_label=False,
                        )

        hindi_display = translation_displays["hi"]
        tamil_display = translation_displays["ta"]
        telugu_display = translation_displays["te"]
        kannada_display = translation_displays["kn"]
        malayalam_display = translation_displays["ml"]
        marathi_display = translation_displays["mr"]
        gujarati_display = translation_displays["gu"]
        bengali_display = translation_displays["bn"]
        punjabi_display = translation_displays["pa"]

        # Analysis section
        gr.Markdown("### 🧠 AI Analysis")

        emotion_badge = gr.HTML(value=agent._get_emotion_badge())

        with gr.Row():
            summary_display = gr.Textbox(
                label="📌 Summary",
                lines=6,
                interactive=False,
                value="Summary will appear here...",
            )

        # Wire up the process button
        process_button.click(
            agent.process_audio_file,
            inputs=[audio_input, source_language],
            outputs=[
                process_status,
                transcript_display,
                hindi_display,
                tamil_display,
                telugu_display,
                kannada_display,
                malayalam_display,
                marathi_display,
                gujarati_display,
                bengali_display,
                punjabi_display,
                emotion_badge,
                summary_display,
            ],
        )

        # Wire up per-language play buttons
        for lang_code, button in translation_play_buttons.items():

            def _make_play_handler(lang_code=lang_code):
                async def _play(gender):
                    return await agent.play_translation(lang_code, gender)

                return _play

            button.click(
                _make_play_handler(),
                inputs=[voice_gender],
                outputs=[translation_audio_players[lang_code]],
            )

        # Instructions
        gr.Markdown("""
        ---
        ### How to Use
        1. **Select Source Language**: Choose the language of your audio file
        2. **Initialize**: Click "Initialize" to set up the transcription engine
        3. **Upload Audio**: Select an audio file (WAV, MP3, etc.)
        4. **Process**: Click "Process" to transcribe and translate
        5. **View Results**: See transcription and translations in 9 Indian languages

        ### Supported Indian Languages
        - 🇮🇳 Hindi (हिंदी)
        - 🇮🇳 Tamil (தமிழ்)
        - 🇮🇳 Telugu (తెలుగు)
        - 🇮🇳 Kannada (ಕನ್ನಡ)
        - 🇮🇳 Malayalam (മലയാളം)
        - 🇮🇳 Marathi (मराठी)
        - 🇮🇳 Gujarati (ગુજરાતી)
        - 🇮🇳 Bengali (বাঙ্গালি)
        - 🇮🇳 Punjabi (ਪੰਜਾਬੀ)

        ### Features
        - 🎤 Real-time transcription via Speechmatics RT
        - 🌐 Translation to all 9 major Indian languages
        - 😊 AI-powered sentiment detection
        - 📝 Automatic summary generation

        ### API Requirements
        - **SPEECHMATICS_API_KEY**: Get from https://developer.speechmatics.com
        - **GOOGLE_API_KEY**: Get from https://makersuite.google.com/app/apikey
        """)

    return interface


async def main():
    """Launch the Gradio application"""
    interface = create_ui()
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
    )


if __name__ == "__main__":
    interface = create_ui()
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True,
    )
