"""
AI-powered analysis engine using Google Generative AI (Gemini)
Provides real-time sentiment analysis and bullet-point summaries
"""

import asyncio
import logging
from typing import Optional, Dict
from enum import Enum
import google.generativeai as genai

import config

logger = logging.getLogger(__name__)


class Sentiment(str, Enum):
    """Sentiment classification"""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"


class AnalysisEngine:
    """Analyzes transcripts for sentiment and generates summaries using Gemini"""

    def __init__(self, api_key: str):
        """
        Initialize the analysis engine
        
        Args:
            api_key: Google Generative AI API key
        """
        # genai.configure(api_key=api_key); self.model = genai.GenerativeModel("gemini-flash-latest")  # original direct-to-Google, kept for rollback
        if config.USE_OMNIROUTE:
            self.model = config.get_omniroute_model()
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel("gemini-flash-latest")
        self.analysis_cache: Dict[str, tuple] = {}

    async def analyze_sentiment(self, text: str) -> Dict[str, any]:
        """
        Analyze sentiment of the given text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dict with sentiment and confidence score (0-1)
        """
        if not text or not text.strip():
            return {
                "sentiment": Sentiment.NEUTRAL,
                "confidence": 0.0,
                "emotion": "neutral",
            }

        try:
            prompt = f"""Analyze the sentiment of this text and provide a concise emotion label.

Text: "{text}"

Respond in this exact format (3 lines):
SENTIMENT: [positive/negative/neutral/mixed]
CONFIDENCE: [0.0-1.0]
EMOTION: [single word emotion label, e.g., happy, angry, confused, satisfied]

Only provide these 3 lines, nothing else."""

            response = self.model.generate_content(prompt)
            result = self._parse_sentiment_response(response.text)
            return result

        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return {
                "sentiment": Sentiment.NEUTRAL,
                "confidence": 0.0,
                "emotion": "unknown",
            }

    async def generate_summary(self, text: str, max_bullets: int = 5) -> str:
        """
        Generate a bullet-point summary of the transcript
        
        Args:
            text: Transcript text to summarize
            max_bullets: Maximum number of bullet points
            
        Returns:
            Markdown-formatted bullet-point summary
        """
        if not text or not text.strip():
            return "No content to summarize"

        # Check cache
        cache_key = f"summary:{text[:100]}"
        if cache_key in self.analysis_cache:
            return self.analysis_cache[cache_key][1]

        try:
            prompt = f"""Create a concise bullet-point summary of this transcript in {max_bullets} key points.

Transcript: "{text}"

Format as markdown bullet points (use • symbol). Be specific and capture key information.
Only provide the bullet points, nothing else."""

            response = self.model.generate_content(prompt)
            summary = response.text.strip()

            # Cache the result
            self.analysis_cache[cache_key] = (text, summary)
            return summary

        except Exception as e:
            logger.error(f"Summary generation error: {e}")
            return "Error generating summary"

    async def analyze_rolling_transcript(
        self, current_transcript: str
    ) -> Dict[str, any]:
        """
        Perform complete analysis on current transcript state
        
        Args:
            current_transcript: Current transcript text
            
        Returns:
            Dictionary with sentiment, emotion, and summary
        """
        sentiment_result = await self.analyze_sentiment(current_transcript)
        summary = await self.generate_summary(current_transcript)

        return {
            "sentiment": sentiment_result["sentiment"],
            "confidence": sentiment_result["confidence"],
            "emotion": sentiment_result["emotion"],
            "summary": summary,
            "text_length": len(current_transcript),
        }

    def _parse_sentiment_response(self, response_text: str) -> Dict[str, any]:
        """
        Parse sentiment response from Gemini
        
        Args:
            response_text: Raw response text
            
        Returns:
            Parsed sentiment data
        """
        result = {
            "sentiment": Sentiment.NEUTRAL,
            "confidence": 0.5,
            "emotion": "neutral",
        }

        lines = response_text.strip().split("\n")

        for line in lines:
            if line.startswith("SENTIMENT:"):
                sentiment_str = line.replace("SENTIMENT:", "").strip().lower()
                try:
                    result["sentiment"] = Sentiment(sentiment_str)
                except ValueError:
                    result["sentiment"] = Sentiment.NEUTRAL

            elif line.startswith("CONFIDENCE:"):
                try:
                    confidence = float(
                        line.replace("CONFIDENCE:", "").strip()
                    )
                    result["confidence"] = max(0.0, min(1.0, confidence))
                except ValueError:
                    result["confidence"] = 0.5

            elif line.startswith("EMOTION:"):
                emotion = line.replace("EMOTION:", "").strip().lower()
                result["emotion"] = emotion if emotion else "neutral"

        return result

    def get_sentiment_color(self, sentiment: Sentiment) -> str:
        """
        Get a color code for the sentiment badge
        
        Args:
            sentiment: Sentiment enum value
            
        Returns:
            Hex color code
        """
        colors = {
            Sentiment.POSITIVE: "#22c55e",  # green
            Sentiment.NEGATIVE: "#ef4444",  # red
            Sentiment.NEUTRAL: "#94a3b8",   # slate
            Sentiment.MIXED: "#f97316",     # orange
        }
        return colors.get(sentiment, "#94a3b8")


async def main():
    """Example usage of AnalysisEngine"""
    import os

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not set in environment")

    engine = AnalysisEngine(api_key=api_key)

    test_transcripts = [
        "I'm so happy with how the meeting went! We solved all the issues.",
        "This is terrible. Everything went wrong and I'm frustrated.",
        "The weather is nice today. I went to the store.",
    ]

    for transcript in test_transcripts:
        print(f"\nTranscript: {transcript}")
        analysis = await engine.analyze_rolling_transcript(transcript)
        print(f"Sentiment: {analysis['sentiment']} ({analysis['confidence']:.2f})")
        print(f"Emotion: {analysis['emotion']}")
        print(f"Summary:\n{analysis['summary']}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
