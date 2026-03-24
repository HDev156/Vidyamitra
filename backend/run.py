#!/usr/bin/env python3
"""
Simple wrapper to run the FastAPI app with proper module loading
"""
import os
import sys
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Verify OpenAI API key
openai_key = os.getenv("OPENAI_API_KEY")
if not openai_key:
    print("ERROR: OPENAI_API_KEY not found in .env file")
    sys.exit(1)

print(f"✅ OpenAI API Key loaded: {openai_key[:20]}...")

# Import and run the app
from ws_openai_streaming import router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="REAL Streaming AI Mentor",
    description="Real end-to-end streaming voice AI with OpenAI GPT-4o-mini",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include WebSocket router
app.include_router(router, tags=["REAL Streaming AI Mentor"])

@app.get("/")
async def root():
    return {
        "message": "REAL Streaming AI Mentor API",
        "version": "3.0.0",
        "status": "REAL_STREAMING",
        "websocket": "/ws/mentor",
        "llm": "OpenAI GPT-4o-mini"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "3.0.0",
        "streaming": "REAL",
        "websocket_endpoint": "/ws/mentor",
        "llm": "OpenAI GPT-4o-mini",
        "openai_configured": bool(openai_key)
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting AI Mentor with OpenAI GPT-4o-mini...")
    uvicorn.run(app, host="0.0.0.0", port=8001)
