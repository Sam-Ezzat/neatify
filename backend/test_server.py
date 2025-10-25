#!/usr/bin/env python3
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

# Test environment loading
from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env"
print(f"Looking for .env at: {env_path}")
print(f".env exists: {env_path.exists()}")

load_dotenv(env_path)
api_key = os.getenv('OPENAI_API_KEY', '')
print(f"API key loaded: {bool(api_key)}")
print(f"API key format: {api_key[:10]}..." if api_key else "No API key")

# Create a simple FastAPI app to test
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/test")
async def test():
    return {"message": "Hello World"}

@app.get("/api/ai/status")
async def get_ai_status():
    try:
        openai_key = os.getenv("OPENAI_API_KEY", "")
        api_key_configured = bool(openai_key and openai_key.startswith("sk-"))
        
        return {
            "embeddings_available": False,
            "gpt_available": api_key_configured,
            "image_analysis_available": False,
            "models_loaded": False,
            "api_key_configured": api_key_configured
        }
    except Exception as e:
        print(f"Error in AI status endpoint: {e}")
        return {
            "embeddings_available": False,
            "gpt_available": False,
            "image_analysis_available": False,
            "models_loaded": False,
            "api_key_configured": False,
            "error": str(e)
        }

if __name__ == "__main__":
    print("Starting test server...")
    uvicorn.run(app, host="127.0.0.1", port=8002)