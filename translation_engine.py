"""
Multi-language translation module using Google Generative AI (Gemini)
Handles simultaneous translation to multiple target languages
"""

import asyncio
import logging
import os
import tempfile
from typing import Dict, List
import edge_tts
import google.generativeai as genai
from gtts import gTTS

import config

logger = logging.getLogger(__name__)

# Neural male/female voice pairs per language (edge-tts). Punjabi has no
# edge-tts voice, so it falls back to gTTS's single voice for both genders.
VOICE_MAP: Dict[str, Dict[str, str]] = {
    "hi": {"male": "hi-IN-MadhurNeural", "female": "hi-IN-SwaraNeural"},
    "ta": {"male": "ta-IN-ValluvarNeural", "female": "ta-IN-PallaviNeural"},
    "te": {"male": "te-IN-MohanNeural", "female": "te-IN-ShrutiNeural"},
    "kn": {"male": "kn-IN-GaganNeural", "female": "kn-IN-SapnaNeural"},
    "ml": {"male": "ml-IN-MidhunNeural", "female": "ml-IN-SobhanaNeural"},
    "mr": {"male": "mr-IN-ManoharNeural", "female": "mr-IN-AarohiNeural"},
    "gu": {"male": "gu-IN-NiranjanNeural", "female": "gu-IN-DhwaniNeural"},
    "bn": {"male": "bn-IN-BashkarNeural", "female": "bn-IN-TanishaaNeural"},
}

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


class TranslationEngine:
    """Translates text to multiple languages using Gemini API"""

    def __init__(self, api_key: str):
        """
        Initialize the translation engine
        
        Args:
            api_key: Google Generative AI API key
        """
        # genai.configure(api_key=api_key); self.model = genai.GenerativeModel("gemini-flash-latest")  # original direct-to-Google, kept for rollback
        if config.USE_OMNIROUTE:
            self.model = config.get_omniroute_model()
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-flash-latest")
        self.target_languages = TARGET_LANGUAGES
        self.translation_cache: Dict[str, Dict[str, str]] = {}

    async def translate_text(
        self, text: str, source_lang: str = "en"
    ) -> Dict[str, str]:
        """
        Translate text to all target languages
        
        Args:
            text: Text to translate
            source_lang: Source language code
            
        Returns:
            Dictionary mapping language codes to translated text
        """
        if not text or not text.strip():
            return {lang: "" for lang in self.target_languages.keys()}

        # Check cache
        cache_key = f"{source_lang}:{text}"
        if cache_key in self.translation_cache:
            return self.translation_cache[cache_key]

        try:
            # Create translation prompt
            target_list = ", ".join(self.target_languages.values())
            prompt = f"""Translate the following text to these Indian languages: {target_list}

Text to translate: "{text}"

Provide the translation in this exact format (one per line):
Hindi: [translation]
Tamil: [translation]
Telugu: [translation]
Kannada: [translation]
Malayalam: [translation]
Marathi: [translation]
Gujarati: [translation]
Bengali: [translation]
Punjabi: [translation]

Only provide the translations, nothing else."""

            response = self.model.generate_content(prompt)
            translations = self._parse_translations(response.text)

            # Cache the result
            self.translation_cache[cache_key] = translations
            return translations

        except Exception as e:
            logger.error(f"Translation error: {e}")
            return {lang: "" for lang in self.target_languages.keys()}

    def _parse_translations(self, response_text: str) -> Dict[str, str]:
        """
        Parse the Gemini response into a dictionary of translations
        
        Args:
            response_text: Raw response from Gemini API
            
        Returns:
            Dictionary mapping language codes to translations
        """
        translations = {}
        lines = response_text.strip().split("\n")

        lang_mapping = {
            "hindi": "hi",
            "tamil": "ta",
            "telugu": "te",
            "kannada": "kn",
            "malayalam": "ml",
            "marathi": "mr",
            "gujarati": "gu",
            "bengali": "bn",
            "punjabi": "pa",
        }

        for line in lines:
            if ":" in line:
                lang_name, translation = line.split(":", 1)
                lang_name = lang_name.strip().lower()
                translation = translation.strip()

                for key, code in lang_mapping.items():
                    if key in lang_name:
                        translations[code] = translation
                        break

        # Fill in any missing languages
        for lang_code in self.target_languages.keys():
            if lang_code not in translations:
                translations[lang_code] = ""

        return translations

    async def text_to_speech(
        self, text: str, lang_code: str, gender: str = "female"
    ) -> str:
        """
        Synthesize speech for a translation and save it to a temp mp3 file

        Args:
            text: Text to speak
            lang_code: Target language code (e.g. 'hi', 'ta')
            gender: 'male' or 'female'

        Returns:
            Path to the generated mp3 file
        """
        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)

        voice = VOICE_MAP.get(lang_code, {}).get(gender)
        if voice:
            await edge_tts.Communicate(text, voice).save(path)
        else:
            await asyncio.to_thread(gTTS(text=text, lang=lang_code).save, path)
        return path

    async def translate_streaming(
        self, text_generator, on_translation_update=None
    ) -> None:
        """
        Continuously translate incoming text
        
        Args:
            text_generator: Async generator yielding text chunks
            on_translation_update: Callback function for translation updates
        """
        accumulated_text = ""

        async for chunk in text_generator:
            accumulated_text += chunk

            # Translate every sentence (when we hit a period)
            if "." in accumulated_text:
                sentences = accumulated_text.split(".")
                # Keep the last incomplete sentence
                accumulated_text = sentences[-1]

                for sentence in sentences[:-1]:
                    sentence = sentence.strip()
                    if sentence:
                        translations = await self.translate_text(
                            sentence + "."
                        )
                        if on_translation_update:
                            on_translation_update(translations)


async def main():
    """Example usage of TranslationEngine"""
    import os

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not set in environment")

    engine = TranslationEngine(api_key=api_key)

    test_texts = [
        "Hello, how are you doing today?",
        "This is a real-time translation system.",
        "It supports multiple languages simultaneously.",
    ]

    for text in test_texts:
        print(f"\nOriginal: {text}")
        translations = await engine.translate_text(text)
        for lang_code, lang_name in engine.target_languages.items():
            translated = translations.get(lang_code, "")
            print(f"{lang_name}: {translated}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
