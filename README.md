# 🇮🇳 Indian Language Translation Agent
**Languages:** [![Python 94.5%](https://img.shields.io/badge/Python-94.5%25-3776AB?style=flat-square)](https://github.com/karitselmuthu/Multilingual_Call_Intelligent_Agent/languages) [![Shell 2.6%](https://img.shields.io/badge/Shell-2.6%25-4EAA25?style=flat-square)](https://github.com/karitselmuthu/Multilingual_Call_Intelligent_Agent/languages) [![Batchfile 2.3%](https://img.shields.io/badge/Batchfile-2.3%25-6E7781?style=flat-square)](https://github.com/karitselmuthu/Multilingual_Call_Intelligent_Agent/languages) [![Dockerfile 0.6%](https://img.shields.io/badge/Dockerfile-0.6%25-2496ED?style=flat-square)](https://github.com/karitselmuthu/Multilingual_Call_Intelligent_Agent/languages)

A real-time speech transcription and multi-language translation system focused on India's 9 major languages. Automatically transcribe audio and translate to Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Bengali, and Punjabi.

## Features ✨

- 🎤 **Real-time Transcription**: Speech-to-text using Speechmatics RT SDK
- 🇮🇳 **Indian Language Translation**: Simultaneous translation to 9 major Indian languages
  - Hindi (हिंदी)
  - Tamil (தமிழ்)
  - Telugu (తెలుగు)
  - Kannada (ಕನ್ನಡ)
  - Malayalam (മലയാളം)
  - Marathi (मराठी)
  - Gujarati (ગુજરાતી)
  - Bengali (বাঙ্গালি)
  - Punjabi (ਪੰਜਾਬੀ)
- 😊 **Sentiment Analysis**: AI-powered emotion detection with confidence scores
- 📝 **Auto-Generated Summaries**: Bullet-point summaries of transcribed content
- 🎨 **Live Gradio UI**: Beautiful, real-time interface showing all translations
- 🚀 **Production-Ready**: Full async support, error handling, and caching

## Project Architecture

```
Gradio Web UI (Browser)
        ↓
CallIntelligenceAgent (app.py)
    ├─→ TranscriptionEngine (Speechmatics RT WebSocket)
    │   └─ Real-time speech-to-text streaming
    ├─→ TranslationEngine (Google Gemini 1.5 Flash)
    │   └─ Simultaneous 9-language Indian translation
    └─→ AnalysisEngine (Google Gemini)
        ├─ Sentiment detection (confidence score)
        └─ Bullet-point summary generation

Configuration: config.py (centralized settings)
Utilities: utils.py (helpers & export)
```

## Prerequisites

You'll need:
1. **Python 3.9+**
2. **Speechmatics API Key** - [Register here](https://developer.speechmatics.com)
3. **Google API Key** - [Get here](https://makersuite.google.com/app/apikey)
4. **Audio files** in WAV, MP3, or other common formats

## Installation

### 1. Clone/Setup the Project

```bash
cd /Users/karthikeyan/Documents/Learning/Projects/Multilingual_Call_Intelligent_Agent
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```
SPEECHMATICS_API_KEY=your_key_here
GOOGLE_API_KEY=your_key_here
```

Optionally, route Gemini calls through a local OmniRoute proxy instead of Google directly (useful for local model routing/caching):
```
USE_OMNIROUTE=true
OMNIROUTE_BASE_URL=http://localhost:20128/v1
OMNIROUTE_API_KEY=your_omniroute_api_key_here
OMNIROUTE_MODEL=auto/fast
```
OmniRoute speaks the OpenAI-compatible `chat.completions` API, not Gemini's native protocol, so this is handled by a separate client (`openai` package) — see `config.get_omniroute_model()`. Leave `USE_OMNIROUTE=false` (default) to use Gemini directly.

## Usage

### Launch the Web UI

```bash
python app.py
```

The Gradio interface will be available at `http://localhost:7860`

### Via Web Interface

1. **Select Source Language**: Choose the language of your audio file
2. **Click Initialize**: Set up the transcription engine
3. **Upload Audio**: Select an audio file (WAV, MP3, etc.)
4. **Click Process** and watch:
   - Transcript appears in real-time
   - All 9 Indian language translations populate simultaneously
   - Sentiment badge shows emotion and confidence
   - Summary generates automatically

### Programmatic Usage

```python
import asyncio
from transcription_engine import TranscriptionEngine
from translation_engine import TranslationEngine
from analysis_engine import AnalysisEngine
import os

async def main():
    # Initialize engines
    speechmatics_key = os.getenv("SPEECHMATICS_API_KEY")
    google_key = os.getenv("GOOGLE_API_KEY")
    
    transcription = TranscriptionEngine(speechmatics_key, language="en")
    translation = TranslationEngine(google_key)
    analysis = AnalysisEngine(google_key)
    
    # Connect and process
    await transcription.connect()
    await transcription.stream_audio_file("audio.wav")
    
    # Get results
    transcript = transcription.get_transcript()
    translations = await translation.translate_text(transcript)
    analysis_result = await analysis.analyze_rolling_transcript(transcript)
    
    print(f"Original: {transcript}")
    print(f"Hindi: {translations['hi']}")
    print(f"Tamil: {translations['ta']}")
    print(f"Sentiment: {analysis_result['sentiment']}")
    print(f"Summary: {analysis_result['summary']}")

asyncio.run(main())
```

## API Keys Setup

### Speechmatics API Key

1. Go to [Speechmatics Developer Portal](https://developer.speechmatics.com)
2. Sign up or log in
3. Create a new API key
4. Copy and paste into `.env`

### Google API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Enable the Generative AI API
4. Copy and paste into `.env`

## Configuration

Edit `.env` to customize:

```ini
# Engine language (default: en for English)
SPEECHMATICS_LANGUAGE=en

# Maximum delay for partial transcription (seconds)
SPEECHMATICS_MAX_DELAY=2.0

# Target translation languages (Indian languages)
TARGET_LANGUAGES=hi,ta,te,kn,ml,mr,gu,bn,pa

# Gradio UI settings
APP_HOST=0.0.0.0
APP_PORT=7860
```

## Supported Languages

### Transcription (Source Languages)
- English
- Hindi
- Tamil
- Telugu
- Kannada
- Malayalam
- Marathi
- Gujarati
- Bengali
- Punjabi
- And [40+ more languages](https://developer.speechmatics.com/docs/features/models)

### Translation (Target Languages)
- 🇮🇳 Hindi (hi)
- 🇮🇳 Tamil (ta)
- 🇮🇳 Telugu (te)
- 🇮🇳 Kannada (kn)
- 🇮🇳 Malayalam (ml)
- 🇮🇳 Marathi (mr)
- 🇮🇳 Gujarati (gu)
- 🇮🇳 Bengali (bn)
- 🇮🇳 Punjabi (pa)

### Sentiment Analysis
- Positive (🟢 Green)
- Negative (🔴 Red)
- Neutral (⚫ Slate)
- Mixed (🟠 Orange)

## Performance Notes

- **Transcription**: Real-time with WebSocket streaming
- **Translation**: ~1-2 seconds per sentence via Gemini API
- **Analysis**: ~0.5-1 second via Gemini API
- **UI Updates**: Live streaming with Gradio

### Optimization Tips

1. **Caching**: Translations and analyses are cached to avoid redundant API calls
2. **Async Processing**: All I/O operations use async/await
3. **Partial Results**: UI shows partial transcripts immediately
4. **Rate Limiting**: Consider implementing rate limiting for production use

## Troubleshooting

### "API key not found" Error

Ensure `.env` file exists and contains:
```
SPEECHMATICS_API_KEY=...
GOOGLE_API_KEY=...
```

### Audio File Not Found

Use absolute file path or ensure file exists in current directory

### Transcription Returning Empty

- Check audio quality (should be clear speech)
- Verify language selection matches audio
- Ensure Speechmatics API quota not exceeded

### Translation Errors

- Check Google API quota
- Verify GOOGLE_API_KEY is correct
- Check internet connectivity

### Gradio UI Not Loading

- Verify port 7860 is available
- Try different port: `APP_PORT=7861` in .env
- Check if firewall is blocking

## Advanced Usage

### Custom Sentiment Colors

Edit `analysis_engine.py`, modify `get_sentiment_color()`:

```python
def get_sentiment_color(self, sentiment: Sentiment) -> str:
    colors = {
        Sentiment.POSITIVE: "#22c55e",  # green
        Sentiment.NEGATIVE: "#ef4444",  # red
        Sentiment.NEUTRAL: "#94a3b8",   # slate
        Sentiment.MIXED: "#f97316",     # orange
    }
    return colors.get(sentiment, "#94a3b8")
```

### Custom Summary Format

Modify the prompt in `analysis_engine.py`:

```python
prompt = f"""Create a summary of this transcript...
[Your custom format here]
"""
```

## Export Options

### Save a Session

```python
from utils import save_session

session_data = {
    "transcript": transcript,
    "translations": translations,
    "analysis": analysis_result,
    "timestamp": datetime.now().isoformat()
}

save_session(session_data)
```

### Export Transcript

```python
from utils import export_transcript

export_transcript(
    transcript=transcript,
    translations=translations,
    analysis=analysis_result,
    output_format="json"  # or "html", "md", "txt"
)
```

## Deployment

### Docker (Recommended)

Build and run:
```bash
docker build -t indian-language-agent .
docker run -p 7860:7860 --env-file .env indian-language-agent
```

### Cloud Deployment

**Google Cloud Run:**
```bash
gcloud run deploy indian-language-agent \
  --source . \
  --port 7860 \
  --set-env-vars SPEECHMATICS_API_KEY=...,GOOGLE_API_KEY=...
```

## Use Cases

1. **Customer Service**: Translate customer calls to local Indian languages
2. **Educational Content**: Transcribe lectures and translate to regional languages
3. **News Translation**: Broadcast news in multiple Indian languages
4. **Medical Services**: Translate patient conversations across language barriers
5. **Government Services**: Provide services in citizens' preferred languages
6. **Content Creation**: Generate multilingual transcripts from single recording

## Performance Metrics

Typical end-to-end processing times:

| Step | Duration | Notes |
|------|----------|-------|
| Transcription | Real-time | Depends on audio length |
| Translation (9 langs) | 1-2s | Cached after first request |
| Sentiment Analysis | 0.5-1s | Depends on text length |
| Summary Generation | 1-2s | ~5 bullet points |
| **Total** | **3-6s** | For 30-second audio |

## Cost Estimation

**Per 1-minute call:**
- Speechmatics: ~$0.0083 (Pay-as-you-go)
- Google Generative AI: ~$0.01-0.05
- **Total: ~$0.02-0.06 per minute**

## File Structure

```
📁 Multilingual_Call_Intelligent_Agent/
├── 📄 app.py                    # Main Gradio UI
├── 📄 transcription_engine.py   # Speechmatics RT
├── 📄 translation_engine.py     # Gemini translation
├── 📄 analysis_engine.py        # Sentiment & summary
├── 📄 config.py                 # Configuration
├── 📄 utils.py                  # Utilities
├── 📄 requirements.txt          # Dependencies
├── 📄 .env.example              # Environment template
├── 📄 README.md                 # This file
├── 📄 QUICKSTART.md             # Quick start guide
├── 📄 run.sh                    # macOS/Linux launcher
├── 📄 run.bat                   # Windows launcher
├── 📄 verify.py                 # System verification
└── 📄 Dockerfile                # Docker deployment
```

## Testing

Test individual components:

```bash
# Test transcription
python -c "
import asyncio
from transcription_engine import TranscriptionEngine
import os
engine = TranscriptionEngine(os.getenv('SPEECHMATICS_API_KEY'))
print('Transcription engine ready')
"

# Test translation
python -c "
import asyncio
from translation_engine import TranslationEngine
import os
engine = TranslationEngine(os.getenv('GOOGLE_API_KEY'))
print('Translation engine ready')
"

# Test analysis
python -c "
import asyncio
from analysis_engine import AnalysisEngine
import os
engine = AnalysisEngine(os.getenv('GOOGLE_API_KEY'))
print('Analysis engine ready')
"
```

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review API documentation:
   - [Speechmatics Docs](https://developer.speechmatics.com/docs)
   - [Google Generative AI Docs](https://ai.google.dev/docs)
3. Open an issue in the repository

---

**Built for 🇮🇳 India's linguistic diversity**
