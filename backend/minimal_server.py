"""
Minimal test server for debugging the AI status endpoint
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Create FastAPI app
app = FastAPI(title="Neatify Test API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AIStatusResponse(BaseModel):
    embeddings_available: bool = False
    gpt_available: bool = False
    image_analysis_available: bool = False
    models_loaded: bool = False
    api_key_configured: bool = False
    has_api_key: bool = False

@app.get("/")
async def root():
    return {"message": "Neatify Test API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": "2025-10-24"}

@app.get("/api/ai/status", response_model=AIStatusResponse)
async def get_ai_status():
    """Get AI capabilities status"""
    try:
        # Check if OpenAI API key is configured
        openai_key = os.getenv("OPENAI_API_KEY", "")
        api_key_configured = bool(openai_key and openai_key.startswith("sk-"))
        
        print(f"Debug: API key present: {bool(openai_key)}")
        print(f"Debug: API key starts with sk-: {openai_key.startswith('sk-') if openai_key else False}")
        print(f"Debug: Final status: {api_key_configured}")
        
        return AIStatusResponse(
            embeddings_available=False,
            gpt_available=api_key_configured,
            image_analysis_available=False,
            models_loaded=False,
            api_key_configured=api_key_configured,
            has_api_key=api_key_configured
        )
    except Exception as e:
        print(f"Error in AI status endpoint: {e}")
        import traceback
        traceback.print_exc()
        return AIStatusResponse(
            embeddings_available=False,
            gpt_available=False,
            image_analysis_available=False,
            models_loaded=False,
            api_key_configured=False,
            has_api_key=False
        )

if __name__ == "__main__":
    import uvicorn
    print("Starting minimal test server...")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")