import os
import json
import asyncio
import logging
import base64
import re
from typing import Optional, AsyncGenerator, List
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from deepgram import (
    DeepgramClient,
    LiveOptions,
    LiveTranscriptionEvents
)
from cartesia import Cartesia
import google.generativeai as genai
from core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Configure APIs
DEEPGRAM_API_KEY = settings.DEEPGRAM_API_KEY or "240a0f8673f3e25508d1147600e666afd9f9bc29"
CARTESIA_API_KEY = os.getenv("CARTESIA_API_KEY", "sk_car_XqxLPXoL9gEYVACg2vAF1d")
GEMINI_API_KEY = settings.GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)
llm_model = genai.GenerativeModel("gemini-2.5-flash")

router = APIRouter()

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

def clean_text_for_ui(text: str) -> str:
    """Clean text for UI display while preserving some formatting"""
    # Remove excessive markdown but keep basic formatting
    text = re.sub(r'#{1,6}\s*', '', text)  # Remove headers
    text = re.sub(r'^\s*[-\*\+]\s+', '• ', text, flags=re.MULTILINE)  # Convert to bullets
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # Convert links to clickable format
    text = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', 
                  r'<a href="\2" target="_blank" class="text-blue-600 hover:underline">\1</a>', 
                  text)
    
    return text.strip()

class VoiceMentorSession:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.dg_client = DeepgramClient(DEEPGRAM_API_KEY)
        self.cartesia_client = Cartesia(api_key=CARTESIA_API_KEY)
        self.is_streaming = False
        self.is_interrupted = False
        self.current_llm_task: Optional[asyncio.Task] = None
        self.chat_history = []
        self.voice_id = "95d51f79-c397-46f9-b49a-23763d3eaa2d"  # Cartesia voice
        self.dg_connection = None
        
    async def start_deepgram_stream(self):
        """Start Deepgram live transcription"""
        try:
            options = LiveOptions(
                model="nova-2",
                language="en-US",
                smart_format=True,
                interim_results=True,
                utterance_end_ms="1000",
                vad_events=True,
                encoding="linear16",
                channels=1,
                sample_rate=16000,
            )
            
            self.dg_connection = self.dg_client.listen.asynclive.v("1")
            
            async def on_message(self, result, **kwargs):
                sentence = result.channel.alternatives[0].transcript
                if len(sentence) == 0:
                    return
                
                if result.is_final:
                    await self.websocket.send_json({
                        "type": "transcript_final",
                        "data": sentence
                    })
                    # Process final transcript
                    if sentence.strip():
                        await self.handle_user_input(sentence)
                else:
                    await self.websocket.send_json({
                        "type": "transcript_partial", 
                        "data": sentence
                    })
            
            async def on_error(self, error, **kwargs):
                logger.error(f"Deepgram error: {error}")
            
            self.dg_connection.on(LiveTranscriptionEvents.Transcript, on_message)
            self.dg_connection.on(LiveTranscriptionEvents.Error, on_error)
            
            await self.dg_connection.start()
            logger.info("Deepgram connection started")
            
        except Exception as e:
            logger.error(f"Failed to start Deepgram: {e}")
    
    async def handle_user_input(self, text: str):
        """Handle user input and generate AI response"""
        if self.is_streaming:
            await self.interrupt()
        
        # Start AI response generation
        self.current_llm_task = asyncio.create_task(self.stream_ai_response(text))
    
    async def interrupt(self):
        """Stop current AI generation and audio"""
        self.is_interrupted = True
        self.is_streaming = False
        
        if self.current_llm_task and not self.current_llm_task.done():
            self.current_llm_task.cancel()
        
        await self.websocket.send_json({
            "type": "interrupt",
            "data": "AI interrupted"
        })
        
        logger.info("AI response interrupted")

    async def stream_ai_response(self, user_text: str):
        """Stream AI response with simultaneous text and audio"""
        self.is_streaming = True
        self.is_interrupted = False
        
        try:
            # Add to chat history
            self.chat_history.append({"role": "user", "parts": [user_text]})
            
            # Create chat with history
            history_for_gemini = self.chat_history[:-1] if len(self.chat_history) > 1 else []
            chat = llm_model.start_chat(history=history_for_gemini)
            
            # Enhanced prompt for better responses
            enhanced_prompt = f"""You are an expert AI career mentor. Provide helpful, conversational guidance about careers, skills, interviews, and professional development. Keep responses concise but informative. User question: {user_text}"""
            
            response = chat.send_message(enhanced_prompt, stream=True)
            
            full_response = ""
            current_sentence = ""
            
            for chunk in response:
                if self.is_interrupted or not self.is_streaming:
                    break
                
                text_chunk = chunk.text
                full_response += text_chunk
                
                # Clean text for UI
                clean_ui_text = clean_text_for_ui(text_chunk)
                
                # Send text chunk to UI
                await self.websocket.send_json({
                    "type": "ai_text_chunk",
                    "data": clean_ui_text
                })
                
                # Accumulate for TTS
                current_sentence += text_chunk
                
                # Check for sentence boundaries
                if any(punct in text_chunk for punct in [". ", "! ", "? ", "\n"]):
                    clean_speech = clean_text_for_speech(current_sentence)
                    if clean_speech and len(clean_speech.strip()) > 3:
                        await self.stream_tts(clean_speech)
                    current_sentence = ""
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.01)
            
            # Handle remaining text
            if current_sentence and self.is_streaming and not self.is_interrupted:
                clean_speech = clean_text_for_speech(current_sentence)
                if clean_speech and len(clean_speech.strip()) > 3:
                    await self.stream_tts(clean_speech)
            
            # Add to history
            if not self.is_interrupted:
                self.chat_history.append({"role": "model", "parts": [full_response]})
            
        except asyncio.CancelledError:
            logger.info("AI response generation cancelled")
        except Exception as e:
            logger.error(f"Error in AI response: {e}")
            await self.websocket.send_json({
                "type": "error",
                "data": f"AI response error: {str(e)}"
            })
        finally:
            self.is_streaming = False

    async def stream_tts(self, text: str):
        """Stream TTS audio chunks"""
        if self.is_interrupted or not self.is_streaming:
            return
            
        try:
            # Generate audio with Cartesia
            response = self.cartesia_client.tts.sse(
                model_id="sonic-english",
                transcript=text,
                voice_id=self.voice_id,
                stream=True,
                output_format={
                    "container": "raw",
                    "encoding": "pcm_s16le", 
                    "sample_rate": 44100,
                }
            )
            
            for event in response:
                if self.is_interrupted or not self.is_streaming:
                    break
                    
                audio_data = base64.b64encode(event["audio"]).decode("utf-8")
                await self.websocket.send_json({
                    "type": "ai_audio_chunk",
                    "data": audio_data
                })
                
        except Exception as e:
            logger.error(f"TTS error: {e}")

    async def process_audio_chunk(self, audio_data: bytes):
        """Process incoming audio from user"""
        if self.dg_connection:
            try:
                await self.dg_connection.send(audio_data)
            except Exception as e:
                logger.error(f"Error sending audio to Deepgram: {e}")

    async def close(self):
        """Clean up resources"""
        self.is_streaming = False
        self.is_interrupted = True
        
        if self.current_llm_task and not self.current_llm_task.done():
            self.current_llm_task.cancel()
        
        if self.dg_connection:
            try:
                await self.dg_connection.finish()
            except:
                pass
@router.websocket("/ws/ai-mentor")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    session = VoiceMentorSession(websocket)
    
    options = LiveOptions(
        model="nova-2",
        language="en-US",
        smart_format=True,
    )
    
    dg_connection = session.dg_client.listen.live.v("1")
    
    async def on_message(result, **kwargs):
        sentence = result.channel.alternatives[0].transcript
        if not sentence:
            return
        
        if result.is_final:
            await websocket.send_json({
                "type": "user_text",
                "data": sentence
            })
            if session.current_llm_task:
                session.current_llm_task.cancel()
            session.current_llm_task = asyncio.create_task(session.stream_llm_and_tts(sentence))
        else:
            await websocket.send_json({
                "type": "user_text_interim",
                "data": sentence
            })

    dg_connection.on("Results", on_message)
    dg_connection.start(options)
    
    try:
        while True:
            message = await websocket.receive_text()
            data = json.loads(message)
            
            if data["type"] == "user_audio":
                audio_bytes = base64.b64decode(data["data"])
                dg_connection.send(audio_bytes)
                
            elif data["type"] == "interrupt":
                session.is_streaming = False
                if session.current_llm_task:
                    session.current_llm_task.cancel()
                await websocket.send_json({"type": "interrupt_success"})
                
            elif data["type"] == "user_text":
                if session.current_llm_task:
                    session.current_llm_task.cancel()
                session.current_llm_task = asyncio.create_task(session.stream_llm_and_tts(data["data"]))

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        dg_connection.finish()

@router.websocket("/ws/mentor")
async def websocket_mentor_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time AI mentor conversation"""
    await websocket.accept()
    session = VoiceMentorSession(websocket)
    
    try:
        # Start Deepgram connection
        await session.start_deepgram_stream()
        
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
                
                if message_type == "audio_chunk":
                    # Process audio data
                    audio_bytes = base64.b64decode(data["data"])
                    await session.process_audio_chunk(audio_bytes)
                
                elif message_type == "text_message":
                    # Handle direct text input
                    text = data["data"]
                    await session.handle_user_input(text)
                
                elif message_type == "interrupt":
                    # User wants to interrupt AI
                    await session.interrupt()
                
                elif message_type == "start_listening":
                    # Start voice input
                    await session.start_deepgram_stream()
                
                elif message_type == "stop_listening":
                    # Stop voice input but keep connection
                    if session.dg_connection:
                        await session.dg_connection.finish()
                        session.dg_connection = None
                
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
        await session.close()