import os
import json
import asyncio
import logging
import base64
import re
from typing import Optional, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from deepgram import (
    DeepgramClient,
    LiveTranscriptionEvents,
    LiveOptions,
)
import google.generativeai as genai

logger = logging.getLogger(__name__)
router = APIRouter()

# API Configuration
DEEPGRAM_API_KEY = "240a0f8673f3e25508d1147600e666afd9f9bc29"
CARTESIA_API_KEY = "sk_car_XqxLPXoL9gEYVACg2vAF1d"
GEMINI_API_KEY = "AIzaSyDBdFD6iZjzYXQnX8pms1HLP3US3nExzb"

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

def clean_text_for_tts(text: str) -> str:
    """Clean text for TTS - remove markdown and make speech-friendly"""
    # Remove markdown
    text = re.sub(r'[#*_`>-]', '', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'`(.*?)`', r'\1', text)
    text = re.sub(r'#{1,6}\s*', '', text)
    
    # Convert links to speech
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', 
                  lambda m: f"{m.group(1)} at {m.group(2).replace('https://', '').replace('http://', '').replace('www.', '')}", 
                  text)
    
    # Clean lists
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # Clean whitespace
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

class RealtimeMentorSession:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.deepgram_client = DeepgramClient(DEEPGRAM_API_KEY)
        self.deepgram_connection = None
        
        # State management
        self.is_ai_speaking = False
        self.is_user_speaking = False
        self.current_ai_task: Optional[asyncio.Task] = None
        self.current_tts_tasks = []
        
        # Chat history for context
        self.chat_history = []
        
        # Gemini model
        self.model = genai.GenerativeModel("gemini-1.5-flash")
        
    async def start_deepgram_connection(self):
        """Initialize Deepgram streaming connection"""
        try:
            # Configure Deepgram for real-time streaming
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
            
            # Create connection
            self.deepgram_connection = self.deepgram_client.listen.asynclive.v("1")
            
            # Set up event handlers
            self.deepgram_connection.on(LiveTranscriptionEvents.Transcript, self._on_transcript)
            self.deepgram_connection.on(LiveTranscriptionEvents.Error, self._on_deepgram_error)
            
            # Start connection
            await self.deepgram_connection.start()
            logger.info("Deepgram connection established")
            
        except Exception as e:
            logger.error(f"Failed to start Deepgram: {e}")
            await self._send_error(f"Speech recognition error: {str(e)}")
    
    async def _on_transcript(self, *args, **kwargs):
        """Handle Deepgram transcript events"""
        try:
            # Extract result from args/kwargs
            result = args[1] if len(args) > 1 else kwargs.get('result')
            if not result or not hasattr(result, 'channel'):
                return
                
            sentence = result.channel.alternatives[0].transcript
            if not sentence:
                return
            
            if result.is_final:
                # Final transcript - trigger AI response
                await self._send_event("transcript_final", sentence)
                if sentence.strip():
                    # User finished speaking - start AI response
                    await self._handle_user_input(sentence)
            else:
                # Partial transcript - show live typing
                await self._send_event("transcript_partial", sentence)
                
        except Exception as e:
            logger.error(f"Transcript processing error: {e}")
    
    async def _on_deepgram_error(self, *args, **kwargs):
        """Handle Deepgram errors"""
        error = args[1] if len(args) > 1 else kwargs.get('error', 'Unknown error')
        logger.error(f"Deepgram error: {error}")
        await self._send_error(f"Speech recognition error: {str(error)}")
    
    async def _handle_user_input(self, text: str):
        """Process user input and start AI response streaming"""
        try:
            # If AI is currently speaking, interrupt it
            if self.is_ai_speaking:
                await self._interrupt_ai()
            
            # Add user message to history
            self.chat_history.append({"role": "user", "parts": [text]})
            
            # Start AI response generation (non-blocking)
            self.current_ai_task = asyncio.create_task(self._stream_ai_response(text))
            
        except Exception as e:
            logger.error(f"Error handling user input: {e}")
            await self._send_error(f"Processing error: {str(e)}")
    
    async def _stream_ai_response(self, user_text: str):
        """Stream AI response with parallel text and audio generation"""
        self.is_ai_speaking = True
        
        try:
            # Create chat session with history
            history = self.chat_history[:-1] if len(self.chat_history) > 1 else []
            chat = self.model.start_chat(history=history)
            
            # Enhanced prompt for conversational responses
            prompt = f"""You are an expert AI career mentor. Provide helpful, conversational guidance about careers, skills, interviews, and professional development. Keep responses concise but informative. Be natural and conversational.

User: {user_text}"""
            
            # Start streaming response
            response = chat.send_message(prompt, stream=True)
            
            full_response = ""
            current_chunk = ""
            
            # Process streaming chunks
            for chunk in response:
                if not self.is_ai_speaking:  # Check for interruption
                    break
                
                text_chunk = chunk.text
                full_response += text_chunk
                current_chunk += text_chunk
                
                # Send text chunk immediately
                await self._send_event("ai_text_chunk", text_chunk)
                
                # Check for sentence boundaries for TTS
                if any(punct in text_chunk for punct in ['. ', '! ', '? ', '\n']):
                    if current_chunk.strip():
                        # Start TTS for this sentence (parallel)
                        tts_task = asyncio.create_task(self._generate_tts_chunk(current_chunk))
                        self.current_tts_tasks.append(tts_task)
                    current_chunk = ""
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.01)
            
            # Handle remaining text
            if current_chunk.strip() and self.is_ai_speaking:
                tts_task = asyncio.create_task(self._generate_tts_chunk(current_chunk))
                self.current_tts_tasks.append(tts_task)
            
            # Add to chat history
            if self.is_ai_speaking:
                self.chat_history.append({"role": "model", "parts": [full_response]})
            
        except asyncio.CancelledError:
            logger.info("AI response generation cancelled")
        except Exception as e:
            logger.error(f"AI response error: {e}")
            await self._send_error(f"AI response error: {str(e)}")
        finally:
            # Wait for TTS tasks to complete
            if self.current_tts_tasks:
                await asyncio.gather(*self.current_tts_tasks, return_exceptions=True)
                self.current_tts_tasks.clear()
            
            self.is_ai_speaking = False
    
    async def _generate_tts_chunk(self, text: str):
        """Generate TTS for a text chunk (mock implementation)"""
        try:
            # Clean text for TTS
            clean_text = clean_text_for_tts(text)
            if not clean_text or len(clean_text.strip()) < 3:
                return
            
            # Mock TTS generation (replace with actual Cartesia API)
            # For now, simulate audio generation
            await asyncio.sleep(0.1)  # Simulate TTS processing time
            
            # Mock audio data (in real implementation, this would be from Cartesia)
            mock_audio = b"mock_audio_data_" + clean_text.encode()[:100]
            audio_b64 = base64.b64encode(mock_audio).decode()
            
            # Send audio chunk
            await self._send_event("ai_audio_chunk", audio_b64)
            
        except Exception as e:
            logger.error(f"TTS generation error: {e}")
    
    async def _interrupt_ai(self):
        """Interrupt current AI generation and TTS"""
        self.is_ai_speaking = False
        
        # Cancel current AI task
        if self.current_ai_task and not self.current_ai_task.done():
            self.current_ai_task.cancel()
        
        # Cancel TTS tasks
        for task in self.current_tts_tasks:
            if not task.done():
                task.cancel()
        self.current_tts_tasks.clear()
        
        # Notify frontend
        await self._send_event("interrupt", "AI interrupted")
        logger.info("AI response interrupted")
    
    async def process_audio_chunk(self, audio_data: bytes):
        """Process incoming audio from user"""
        if self.deepgram_connection:
            try:
                await self.deepgram_connection.send(audio_data)
            except Exception as e:
                logger.error(f"Error sending audio to Deepgram: {e}")
    
    async def handle_text_message(self, text: str):
        """Handle direct text input from user"""
        await self._handle_user_input(text)
    
    async def handle_interrupt(self):
        """Handle user interrupt request"""
        await self._interrupt_ai()
    
    async def _send_event(self, event_type: str, data: Any):
        """Send event to frontend"""
        try:
            await self.websocket.send_json({
                "type": event_type,
                "data": data
            })
        except Exception as e:
            logger.error(f"Error sending event {event_type}: {e}")
    
    async def _send_error(self, message: str):
        """Send error message to frontend"""
        await self._send_event("error", message)
    
    async def close(self):
        """Clean up resources"""
        self.is_ai_speaking = False
        
        # Cancel tasks
        if self.current_ai_task and not self.current_ai_task.done():
            self.current_ai_task.cancel()
        
        for task in self.current_tts_tasks:
            if not task.done():
                task.cancel()
        
        # Close Deepgram connection
        if self.deepgram_connection:
            try:
                await self.deepgram_connection.finish()
            except:
                pass
        
        logger.info("Realtime mentor session closed")

@router.websocket("/ws/mentor")
async def realtime_mentor_websocket(websocket: WebSocket):
    """Real-time AI Mentor WebSocket endpoint"""
    await websocket.accept()
    session = RealtimeMentorSession(websocket)
    
    try:
        # Initialize Deepgram connection
        await session.start_deepgram_connection()
        
        # Send ready signal
        await session._send_event("ready", "AI Mentor ready for real-time conversation")
        
        # Main message loop
        while True:
            try:
                message = await websocket.receive()
                
                if message["type"] == "websocket.disconnect":
                    break
                
                # Parse message
                data = json.loads(message["text"])
                message_type = data.get("type")
                
                if message_type == "audio_chunk":
                    # Process streaming audio
                    audio_bytes = base64.b64decode(data["data"])
                    await session.process_audio_chunk(audio_bytes)
                
                elif message_type == "text_message":
                    # Handle text input
                    text = data["data"]
                    await session.handle_text_message(text)
                
                elif message_type == "interrupt":
                    # Handle user interrupt
                    await session.handle_interrupt()
                
                elif message_type == "start_listening":
                    # Start audio streaming
                    await session.start_deepgram_connection()
                
                elif message_type == "stop_listening":
                    # Stop audio streaming
                    if session.deepgram_connection:
                        await session.deepgram_connection.finish()
                        session.deepgram_connection = None
                
            except json.JSONDecodeError:
                await session._send_error("Invalid JSON format")
            except Exception as e:
                logger.error(f"Message processing error: {e}")
                await session._send_error(f"Message processing error: {str(e)}")
    
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await session.close()