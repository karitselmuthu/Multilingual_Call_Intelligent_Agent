@echo off
REM Startup script for Multilingual Call Intelligent Agent (Windows)

echo.
echo 🚀 Multilingual Call Intelligent Agent
echo =======================================
echo.

REM Check if .env file exists
if not exist .env (
    echo ⚠️  .env file not found!
    if exist .env.example (
        echo Creating .env from .env.example...
        copy .env.example .env
        echo ✅ .env created. Please edit it with your API keys:
        echo    - SPEECHMATICS_API_KEY
        echo    - GOOGLE_API_KEY
        pause
        exit /b 1
    ) else (
        echo ❌ .env.example not found!
        pause
        exit /b 1
    )
)

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.9+
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Check if virtual environment exists
if not exist venv (
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created
)

echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

echo 📥 Installing/updating dependencies...
pip install -q -r requirements.txt

echo.
echo ✅ All checks passed!
echo.
echo 🌐 Starting Multilingual Call Intelligent Agent...
echo 📱 Access the UI at: http://localhost:7860
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py
pause
