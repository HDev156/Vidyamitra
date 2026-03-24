import os
import json
import asyncio
import logging
import base64
import re
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
router = APIRouter()

# API Keys (hardcoded for demo)
GEMINI_API_KEY = "AIzaSyDBdFD6iZjzYXQnX8pms1HLP3US3nExzb"

def clean_text_for_speech(text: str) -> str:
    """Clean text for both TTS and UI display"""
    # Remove markdown symbols
    text = re.sub(r'[#\*_\-`>]', '', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
    text = re.sub(r'`(.*?)`', r'\1', text)        # Code
    text = re.sub(r'#{1,6}\s*', '', text)         # Headers
    
    # Convert links to natural speech
    text = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', 
                  lambda m: f"{m.group(1)} at {m.group(2).replace('https://', '').replace('http://', '').replace('www.', '')}", 
                  text)
    
    # Convert lists to natural speech
    text = re.sub(r'^\s*[-\*\+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # Clean up extra whitespace
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

class VoiceMentorSession:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.is_streaming = False
        self.chat_history = []
        
    async def handle_user_input(self, text: str):
        """Handle user input and generate AI response"""
        try:
            # Simple echo response for now (replace with actual AI)
            response_text = f"I received your message: {text}. This is a demo response from the AI Mentor system."
            
            # Send response chunks
            words = response_text.split()
            for i, word in enumerate(words):
                if i == 0:
                    chunk = word
                else:
                    chunk = " " + word
                    
                await self.websocket.send_json({
                    "type": "ai_text_chunk",
                    "data": chunk
                })
                
                # Small delay to simulate streaming
                await asyncio.sleep(0.1)
                
        except Exception as e:
            logger.error(f"Error in AI response: {e}")
            await self.websocket.send_json({
                "type": "error",
                "data": f"AI response error: {str(e)}"
            })

@router.websocket("/ws/mentor")
async def websocket_mentor_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time AI mentor conversation"""
    await websocket.accept()
    session = VoiceMentorSession(websocket)
    
    try:
        # Send ready signal
        await websocket.send_json({
            "type": "ready",
            "data": "AI Mentor ready for conversation"
        })
        
        while True:
            try:
                message = await websocket.receive()
                
                if message["type"] == "websocket.disconnect":
                    break
                
                data = json.loads(message["text"])
                message_type = data.get("type")
                
                if message_type == "text_message":
                    # Handle direct text input
                    text = data["data"]
                    await session.handle_user_input(text)
                
                elif message_type == "interrupt":
                    # User wants to interrupt AI
                    await websocket.send_json({
                        "type": "interrupt",
                        "data": "AI interrupted"
                    })
                
            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "data": "Invalid JSON format"
                })
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                await websocket.send_json({
                    "type": "error", 
                    "data": str(e)
                })
                
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        logger.info("WebSocket session ended")