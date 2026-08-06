"""
Central configuration for the Multilingual Call Intelligent Agent
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root
PROJECT_ROOT = Path(__file__).parent

# API Configuration
SPEECHMATICS_API_KEY = os.getenv("SPEECHMATICS_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# OmniRoute (local proxy) Configuration - routes model calls through a local
# OmniRoute instance instead of Google's endpoint when enabled. OmniRoute speaks
# the OpenAI-compatible chat.completions API, not Gemini's native protocol, so
# it needs its own client rather than genai's client_options endpoint override.
USE_OMNIROUTE = os.getenv("USE_OMNIROUTE", "false").lower() == "true"
OMNIROUTE_BASE_URL = os.getenv("OMNIROUTE_BASE_URL", "http://localhost:20128/v1")
OMNIROUTE_API_KEY = os.getenv("OMNIROUTE_API_KEY", "omniroute-local")
OMNIROUTE_MODEL = os.getenv("OMNIROUTE_MODEL", "auto/fast")


def get_omniroute_model():
    """Return a genai.GenerativeModel-compatible shim (.generate_content(prompt).text) backed by OmniRoute."""
    from types import SimpleNamespace
    from openai import OpenAI

    client = OpenAI(base_url=OMNIROUTE_BASE_URL, api_key=OMNIROUTE_API_KEY)

    class _OmniRouteModel:
        def generate_content(self, prompt: str):
            completion = client.chat.completions.create(
                model=OMNIROUTE_MODEL,
                messages=[{"role": "user", "content": prompt}],
            )
            return SimpleNamespace(text=completion.choices[0].message.content)

    return _OmniRouteModel()

# Application Configuration
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "7860"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Speechmatics Configuration
SPEECHMATICS_LANGUAGE = os.getenv("SPEECHMATICS_LANGUAGE", "en")
SPEECHMATICS_MAX_DELAY = float(os.getenv("SPEECHMATICS_MAX_DELAY", "2.0"))
SPEECHMATICS_APP_ID = "multilingual-call-agent"

# Translation Configuration
TARGET_LANGUAGES = {
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "gu": "Gujarati",
    "bn": "Bengali",
    "pa": "Punjabi",
    "or": "Odia",
}

SUPPORTED_SOURCE_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "mr": "Marathi",
    "gu": "Gujarati",
    "bn": "Bengali",
    "pa": "Punjabi",
    "or": "Odia",
}

# Sentiment Colors
SENTIMENT_COLORS = {
    "positive": "#22c55e",   # Green
    "negative": "#ef4444",   # Red
    "neutral": "#94a3b8",    # Slate
    "mixed": "#f97316",      # Orange
}

# Cache Configuration
ENABLE_TRANSLATION_CACHE = os.getenv("ENABLE_TRANSLATION_CACHE", "true").lower() == "true"
ENABLE_ANALYSIS_CACHE = os.getenv("ENABLE_ANALYSIS_CACHE", "true").lower() == "true"
MAX_CACHE_SIZE = int(os.getenv("MAX_CACHE_SIZE", "1000"))

# Gradio Configuration
GRADIO_THEME = "soft"
GRADIO_SHOW_ERROR = True
GRADIO_SHARE = False

# Audio Processing
AUDIO_CHUNK_SIZE = int(os.getenv("AUDIO_CHUNK_SIZE", "4096"))
AUDIO_SAMPLE_RATE = int(os.getenv("AUDIO_SAMPLE_RATE", "16000"))

# Validation
def validate_config():
    """Validate that all required configurations are set"""
    errors = []
    
    if not SPEECHMATICS_API_KEY:
        errors.append("SPEECHMATICS_API_KEY is not set")
    
    if not GOOGLE_API_KEY:
        errors.append("GOOGLE_API_KEY is not set")
    
    if errors:
        raise ValueError(
            "Configuration errors:\n" + "\n".join([f"  - {e}" for e in errors])
        )

# Export all configuration
__all__ = [
    "PROJECT_ROOT",
    "SPEECHMATICS_API_KEY",
    "GOOGLE_API_KEY",
    "USE_OMNIROUTE",
    "OMNIROUTE_BASE_URL",
    "OMNIROUTE_API_KEY",
    "OMNIROUTE_MODEL",
    "get_omniroute_model",
    "APP_HOST",
    "APP_PORT",
    "LOG_LEVEL",
    "SPEECHMATICS_LANGUAGE",
    "SPEECHMATICS_MAX_DELAY",
    "SPEECHMATICS_APP_ID",
    "TARGET_LANGUAGES",
    "SUPPORTED_SOURCE_LANGUAGES",
    "SENTIMENT_COLORS",
    "ENABLE_TRANSLATION_CACHE",
    "ENABLE_ANALYSIS_CACHE",
    "MAX_CACHE_SIZE",
    "GRADIO_THEME",
    "GRADIO_SHOW_ERROR",
    "GRADIO_SHARE",
    "AUDIO_CHUNK_SIZE",
    "AUDIO_SAMPLE_RATE",
    "validate_config",
]
