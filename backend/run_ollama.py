#!/usr/bin/env python3
"""
FastAPI app with Ollama backend (local LLM - completely free!)
"""
import os
import sys
from dotenv import load_dotenv

# Load .env file
load_dotenv()

print("✅ Ollama Backend Loaded")
print("🚀 Starting AI Mentor with Ollama Mistral (Local LLM - FREE!)...")

# Import and run the app
from ws_ollama_streaming import router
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
    description="Real end-to-end streaming voice AI with Ollama (Local LLM)",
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
        "llm": "Ollama Mistral (Local - FREE!)"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "3.0.0",
        "streaming": "REAL",
        "websocket_endpoint": "/ws/mentor",
        "llm": "Ollama Mistral (Local - FREE!)",
        "ollama_configured": True
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
