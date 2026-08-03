"""
Utility functions for the Multilingual Call Intelligent Agent
"""

import logging
import json
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configure logging for the application
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("app.log"),
        ],
    )


def format_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.now().isoformat()


def save_session(
    session_data: Dict,
    output_path: str = "sessions",
) -> str:
    """
    Save a session to disk
    
    Args:
        session_data: Session data to save
        output_path: Directory to save sessions
        
    Returns:
        Path to saved session file
    """
    output_dir = Path(output_path)
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"session_{timestamp}.json"
    filepath = output_dir / filename
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(session_data, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Session saved to {filepath}")
    return str(filepath)


def load_session(session_path: str) -> Dict:
    """
    Load a session from disk
    
    Args:
        session_path: Path to session file
        
    Returns:
        Session data dictionary
    """
    with open(session_path, "r", encoding="utf-8") as f:
        session_data = json.load(f)
    
    logger.info(f"Session loaded from {session_path}")
    return session_data


def export_transcript(
    transcript: str,
    translations: Dict[str, str],
    analysis: Dict,
    output_format: str = "txt",
    output_path: str = "exports",
) -> str:
    """
    Export transcript with translations and analysis
    
    Args:
        transcript: Original transcript
        translations: Dictionary of translations
        analysis: Analysis results
        output_format: Format (txt, json, html, md)
        output_path: Output directory
        
    Returns:
        Path to exported file
    """
    output_dir = Path(output_path)
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if output_format == "json":
        data = {
            "timestamp": timestamp,
            "transcript": transcript,
            "translations": translations,
            "analysis": {
                "sentiment": str(analysis.get("sentiment", "unknown")),
                "confidence": analysis.get("confidence", 0.0),
                "emotion": analysis.get("emotion", ""),
                "summary": analysis.get("summary", ""),
            },
        }
        filepath = output_dir / f"transcript_{timestamp}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    elif output_format == "md":
        filepath = output_dir / f"transcript_{timestamp}.md"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# Transcript - {timestamp}\n\n")
            f.write(f"## Original Transcript\n{transcript}\n\n")
            f.write("## Translations\n")
            for lang, text in translations.items():
                f.write(f"### {lang.upper()}\n{text}\n\n")
            f.write("## Analysis\n")
            f.write(f"- **Sentiment**: {analysis.get('sentiment', 'unknown')}\n")
            f.write(f"- **Confidence**: {analysis.get('confidence', 0.0):.0%}\n")
            f.write(f"- **Emotion**: {analysis.get('emotion', 'unknown')}\n")
            f.write(f"\n## Summary\n{analysis.get('summary', 'No summary available')}\n")
    
    elif output_format == "html":
        filepath = output_dir / f"transcript_{timestamp}.html"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Transcript</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .section { margin-bottom: 20px; }
        .transcript { background: #f5f5f5; padding: 10px; border-radius: 5px; }
        .translation { background: #f9f9f9; padding: 10px; margin: 5px 0; }
        .analysis { background: #e8f5e9; padding: 10px; border-radius: 5px; }
    </style>
</head>
<body>
""")
            f.write(f"<h1>Transcript - {timestamp}</h1>\n")
            f.write(f"<div class='section'><h2>Original Transcript</h2><div class='transcript'>{transcript}</div></div>\n")
            f.write("<div class='section'><h2>Translations</h2>\n")
            for lang, text in translations.items():
                f.write(f"<div class='translation'><strong>{lang.upper()}:</strong> {text}</div>\n")
            f.write("</div>\n")
            f.write(f"<div class='section analysis'><h2>Analysis</h2>\n")
            f.write(f"<p><strong>Sentiment:</strong> {analysis.get('sentiment', 'unknown')}</p>\n")
            f.write(f"<p><strong>Confidence:</strong> {analysis.get('confidence', 0.0):.0%}</p>\n")
            f.write(f"<p><strong>Emotion:</strong> {analysis.get('emotion', 'unknown')}</p>\n")
            f.write(f"<h3>Summary</h3><p>{analysis.get('summary', 'No summary available')}</p>\n")
            f.write("</div>\n</body>\n</html>\n")
    
    else:  # txt (default)
        filepath = output_dir / f"transcript_{timestamp}.txt"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"Transcript - {timestamp}\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"ORIGINAL TRANSCRIPT:\n{transcript}\n\n")
            f.write("TRANSLATIONS:\n")
            for lang, text in translations.items():
                f.write(f"  {lang.upper()}: {text}\n")
            f.write(f"\nANALYSIS:\n")
            f.write(f"  Sentiment: {analysis.get('sentiment', 'unknown')}\n")
            f.write(f"  Confidence: {analysis.get('confidence', 0.0):.0%}\n")
            f.write(f"  Emotion: {analysis.get('emotion', 'unknown')}\n")
            f.write(f"\nSUMMARY:\n{analysis.get('summary', 'No summary available')}\n")
    
    logger.info(f"Transcript exported to {filepath}")
    return str(filepath)


def parse_language_code(language_display: str) -> str:
    """
    Convert language display name to code
    
    Args:
        language_display: Display name with emoji (e.g., "🇮🇳 English")
        
    Returns:
        Language code (e.g., "en")
    """
    language_map = {
        "🇮🇳 English": "en",
        "🇮🇳 Hindi": "hi",
        "🇮🇳 Tamil": "ta",
        "🇮🇳 Telugu": "te",
        "🇮🇳 Kannada": "kn",
        "🇮🇳 Malayalam": "ml",
        "🇮🇳 Marathi": "mr",
        "🇮🇳 Gujarati": "gu",
        "🇮🇳 Bengali": "bn",
        "🇮🇳 Punjabi": "pa",
    }
    return language_map.get(language_display, "en")


def clean_text(text: str) -> str:
    """
    Clean text for processing
    
    Args:
        text: Text to clean
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = " ".join(text.split())
    # Remove special characters but keep punctuation
    return text.strip()


async def async_retry(
    func,
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
):
    """
    Retry an async function with exponential backoff
    
    Args:
        func: Async function to retry
        max_retries: Maximum number of retries
        delay: Initial delay between retries
        backoff: Backoff multiplier
        
    Returns:
        Result from function or None if all retries failed
    """
    import asyncio
    
    current_delay = delay
    last_error = None
    
    for attempt in range(max_retries):
        try:
            return await func()
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                logger.warning(
                    f"Attempt {attempt + 1} failed: {e}. Retrying in {current_delay}s..."
                )
                await asyncio.sleep(current_delay)
                current_delay *= backoff
            else:
                logger.error(f"All {max_retries} attempts failed: {e}")
    
    raise last_error


__all__ = [
    "setup_logging",
    "format_timestamp",
    "save_session",
    "load_session",
    "export_transcript",
    "parse_language_code",
    "clean_text",
    "async_retry",
]
