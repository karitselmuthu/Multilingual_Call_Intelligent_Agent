# Quick Start Guide - Multilingual Call Intelligent Agent

## 🚀 Get Started in 5 Minutes

### Step 1: Get Your API Keys

**Speechmatics API Key:**
1. Visit https://developer.speechmatics.com
2. Sign up or log in
3. Create a new API key
4. Copy it

**Google API Key:**
1. Visit https://makersuite.google.com/app/apikey
2. Create a new API key
3. Copy it

### Step 2: Clone/Setup the Project

```bash
cd /Users/karthikeyan/Documents/Learning/Projects/Multilingual_Call_Intelligent_Agent
```

### Step 3: Configure Environment

```bash
cp .env.example .env
# Edit .env and add your API keys:
# SPEECHMATICS_API_KEY=your_key_here
# GOOGLE_API_KEY=your_key_here
```

### Step 4: Run the Application

**On macOS/Linux:**
```bash
./run.sh
```

**On Windows:**
```batch
run.bat
```

**Or manually:**
```bash
python3 -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
python app.py
```

### Step 5: Access the UI

Open your browser to: **http://localhost:7860**

## 📋 Project Structure

```
📁 Multilingual_Call_Intelligent_Agent/
├── 📄 app.py                    # Main Gradio UI application
├── 📄 transcription_engine.py   # Speechmatics real-time transcription
├── 📄 translation_engine.py     # Google Generative AI translation
├── 📄 analysis_engine.py        # Sentiment & summary analysis
├── 📄 config.py                 # Centralized configuration
├── 📄 utils.py                  # Helper utilities
├── 📄 requirements.txt          # Python dependencies
├── 📄 .env.example              # Environment template
├── 📄 README.md                 # Full documentation
├── 📄 QUICKSTART.md             # This file
├── 📄 run.sh                    # macOS/Linux launcher
├── 📄 run.bat                   # Windows launcher
└── 📄 Dockerfile                # Docker deployment
```

## 🎯 Key Features

| Feature | Details |
|---------|---------|
| 🎤 Transcription | Real-time speech-to-text via Speechmatics RT |
| 🌐 Translation | Simultaneous translation to 5 languages |
| 😊 Sentiment | AI-powered emotion detection |
| 📝 Summary | Auto-generated bullet points |
| 🎨 UI | Live Gradio interface with real-time updates |

## 💡 Usage

### Via Web Interface

1. **Select Language**: Choose your audio's language
2. **Initialize**: Click "Initialize" button
3. **Upload Audio**: Select an audio file (WAV, MP3, etc.)
4. **Process**: Click "Process" and watch everything update live!
5. **Export**: Results are ready for export/sharing

### Via Python Code

```python
import asyncio
from transcription_engine import TranscriptionEngine
from translation_engine import TranslationEngine
from analysis_engine import AnalysisEngine
import os

async def process_call():
    # Setup engines
    engines = {
        'transcription': TranscriptionEngine(
            os.getenv('SPEECHMATICS_API_KEY'),
            language='en'
        ),
        'translation': TranslationEngine(os.getenv('GOOGLE_API_KEY')),
        'analysis': AnalysisEngine(os.getenv('GOOGLE_API_KEY')),
    }
    
    # Process audio
    await engines['transcription'].connect()
    await engines['transcription'].stream_audio_file('meeting.wav')
    
    # Get results
    transcript = engines['transcription'].get_transcript()
    translations = await engines['translation'].translate_text(transcript)
    analysis = await engines['analysis'].analyze_rolling_transcript(transcript)
    
    # Display results
    print(f"Transcript: {transcript}")
    print(f"Spanish: {translations['es']}")
    print(f"Sentiment: {analysis['sentiment']}")
    print(f"Summary: {analysis['summary']}")

asyncio.run(process_call())
```

## 🐛 Troubleshooting

### "API key not found"
- Check `.env` file exists with your keys
- Verify no typos in key names

### "Connection refused"
- Port 7860 might be in use
- Edit `.env`: `APP_PORT=7861`

### "Audio file not found"
- Use absolute paths: `/full/path/to/audio.wav`
- Check file format is supported (WAV, MP3, etc.)

### "Empty transcript"
- Check audio quality
- Verify source language selection
- Try a clearer audio sample

## 📊 Performance Tips

- 🚀 Cache is enabled by default (faster repeats)
- ⚡ Async processing (non-blocking)
- 💾 Partial results shown immediately
- 🔄 Streaming architecture (not batch)

## 🐳 Docker Deployment

```bash
# Build
docker build -t multilingual-agent .

# Run
docker run -p 7860:7860 \
  -e SPEECHMATICS_API_KEY=your_key \
  -e GOOGLE_API_KEY=your_key \
  multilingual-agent
```

## 📱 Supported Languages

### Source (Transcription)
English, Spanish, French, German, Japanese, Mandarin, and [40+ more](https://developer.speechmatics.com/docs/features/models)

### Target (Translation)
- 🇪🇸 Spanish
- 🇫🇷 French
- 🇩🇪 German
- 🇯🇵 Japanese
- 🇨🇳 Mandarin Chinese

## 📚 Next Steps

1. ✅ Install and run the application
2. 📤 Test with sample audio files
3. 📖 Read [README.md](README.md) for detailed docs
4. 🚀 Deploy to your platform
5. 🔧 Customize and extend as needed

## 🤝 Need Help?

- Check [README.md](README.md) troubleshooting section
- Review API documentation:
  - [Speechmatics](https://developer.speechmatics.com/docs)
  - [Google Generative AI](https://ai.google.dev/docs)
- File an issue on GitHub

---

**Happy transcribing! 🎙️**
