#!/usr/bin/env python3
"""
Verification script for Multilingual Call Intelligent Agent
Tests all components and API connectivity
"""

import sys
import os
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def print_status(test_name, passed, message=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {test_name}")
    if message:
        print(f"     {message}")

def test_environment():
    """Test environment setup"""
    print_header("Testing Environment Setup")
    
    # Check Python version
    import sys
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    passed = sys.version_info >= (3, 9)
    print_status("Python Version", passed, f"Python {py_version}")
    
    # Check .env file
    env_exists = Path(".env").exists()
    print_status(".env File", env_exists, 
                 "Found .env" if env_exists else "Missing .env - run: cp .env.example .env")
    
    # Check dependencies
    try:
        import gradio
        import google.generativeai
        import speechmatics
        import dotenv
        print_status("Required Packages", True, "All packages installed")
    except ImportError as e:
        print_status("Required Packages", False, f"Missing: {e}")
    
    return passed and env_exists

def test_api_keys():
    """Test API keys configuration"""
    print_header("Testing API Keys Configuration")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    speechmatics_key = os.getenv("SPEECHMATICS_API_KEY", "").strip()
    google_key = os.getenv("GOOGLE_API_KEY", "").strip()
    
    sm_valid = bool(speechmatics_key) and len(speechmatics_key) > 10
    goog_valid = bool(google_key) and len(google_key) > 10
    
    print_status(
        "SPEECHMATICS_API_KEY",
        sm_valid,
        f"Key found ({len(speechmatics_key)} chars)" if speechmatics_key else "NOT SET"
    )
    print_status(
        "GOOGLE_API_KEY",
        goog_valid,
        f"Key found ({len(google_key)} chars)" if google_key else "NOT SET"
    )
    
    return sm_valid and goog_valid

def test_imports():
    """Test module imports"""
    print_header("Testing Module Imports")
    
    modules = [
        ("config", "Configuration Module"),
        ("utils", "Utilities Module"),
        ("transcription_engine", "Transcription Engine"),
        ("translation_engine", "Translation Engine"),
        ("analysis_engine", "Analysis Engine"),
    ]
    
    all_passed = True
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print_status(display_name, True)
        except Exception as e:
            print_status(display_name, False, str(e))
            all_passed = False
    
    return all_passed

def test_config():
    """Test configuration"""
    print_header("Testing Configuration")
    
    try:
        from config import (
            SPEECHMATICS_API_KEY,
            GOOGLE_API_KEY,
            TARGET_LANGUAGES,
            SUPPORTED_SOURCE_LANGUAGES,
            APP_PORT,
        )
        
        print_status("Config Loading", True, "All configs loaded successfully")
        print(f"\n  Target Languages: {list(TARGET_LANGUAGES.keys())}")
        print(f"  Supported Sources: {len(SUPPORTED_SOURCE_LANGUAGES)} languages")
        print(f"  App Port: {APP_PORT}")
        
        return True
    except Exception as e:
        print_status("Config Loading", False, str(e))
        return False

def test_google_api():
    """Test Google Generative AI connectivity"""
    print_header("Testing Google Generative AI API")
    
    try:
        import google.generativeai as genai
        from config import GOOGLE_API_KEY
        
        if not GOOGLE_API_KEY:
            print_status("Google API", False, "API key not configured")
            return False
        
        genai.configure(api_key=GOOGLE_API_KEY)
        model = genai.GenerativeModel("gemini-flash-latest")
        
        # Simple test query
        response = model.generate_content("Respond with 'API Connection OK'")
        
        if response.text:
            print_status("Google API Connection", True, 
                        f"Response: '{response.text[:50]}...'")
            return True
        else:
            print_status("Google API Connection", False, "No response from API")
            return False
            
    except Exception as e:
        print_status("Google API Connection", False, str(e))
        return False

def test_speechmatics_api():
    """Test Speechmatics API key"""
    print_header("Testing Speechmatics API")
    
    try:
        from config import SPEECHMATICS_API_KEY
        
        if not SPEECHMATICS_API_KEY:
            print_status("Speechmatics API", False, "API key not configured")
            return False
        
        # Check key format
        if len(SPEECHMATICS_API_KEY) < 10:
            print_status("Speechmatics API Key", False, "Key appears invalid (too short)")
            return False
        
        print_status("Speechmatics API Key", True, 
                    f"Key found ({len(SPEECHMATICS_API_KEY)} chars)")
        
        # Note: Can't test WebSocket without audio
        print("\n⚠️  Note: WebSocket connection requires audio file to test")
        print("   Real connectivity will be tested during audio processing")
        
        return True
        
    except Exception as e:
        print_status("Speechmatics API", False, str(e))
        return False

def test_file_structure():
    """Test project file structure"""
    print_header("Testing File Structure")
    
    required_files = [
        "app.py",
        "transcription_engine.py",
        "translation_engine.py",
        "analysis_engine.py",
        "config.py",
        "utils.py",
        "requirements.txt",
        ".env.example",
        "README.md",
        "QUICKSTART.md",
    ]
    
    all_exist = True
    for filename in required_files:
        exists = Path(filename).exists()
        print_status(filename, exists)
        if not exists:
            all_exist = False
    
    return all_exist

def run_all_tests():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*10 + "🧪 System Verification Test Suite" + " "*14 + "║")
    print("╚" + "="*58 + "╝")
    
    results = {
        "Environment": test_environment(),
        "File Structure": test_file_structure(),
        "API Keys": test_api_keys(),
        "Module Imports": test_imports(),
        "Configuration": test_config(),
        "Speechmatics API": test_speechmatics_api(),
        "Google API": test_google_api(),
    }
    
    print_header("Test Summary")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, result in results.items():
        status = "✅" if result else "❌"
        print(f"  {status} {test_name}")
    
    print(f"\n  Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your system is ready to go!")
        print("\nNext steps:")
        print("  1. Run: ./run.sh (macOS/Linux) or run.bat (Windows)")
        print("  2. Open: http://localhost:7860")
        print("  3. Upload an audio file and click 'Process'")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Ensure .env file exists with correct API keys")
        print("  - Run: pip install -r requirements.txt")
        print("  - Check API keys are valid and properly formatted")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(run_all_tests())
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(2)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
