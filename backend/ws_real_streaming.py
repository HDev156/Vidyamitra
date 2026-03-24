import os
import json
import asyncio
import logging
import base64
import re
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from deepgram import (
    DeepgramClient,
    LiveOptions,
)
from cartesia import Cartesia
import google.generativeai as genai

logger = logging.getLogger(__name__)
router = APIRouter()

# Real API Configuration
DEEPGRAM_API_KEY = "240a0f8673f3e25508d1147600e666afd9f9bc29"
CARTESIA_API_KEY = "sk_car_XqxLPXoL9gEYVACg2vAF1d"
GEMINI_API_KEY = "AIzaSyDBdFD6iZjzYXQnX8pms1HLP3US3nExzb"

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

def clean_text_for_tts(text: str) -> str:
    """Clean text for TTS - remove markdown and make speech-friendly"""
    # Remove markdown symbols
    text = re.sub(r'[#*_`>-]', '', text)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'`(.*?)`', r'\1', text)
    text = re.sub(r'#{1,6}\s*', '', text)
    
    # Convert links to natural speech
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', 
                  lambda m: f"{m.group(1)} at {m.group(2).replace('https://', '').replace('http://', '').replace('www.', '')}", 
                  text)
    
    # Convert lists to natural speech
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # Clean whitespace
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

class RealStreamingMentorSession:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        
        # Real API clients
        self.deepgram_client = DeepgramClient(DEEPGRAM_API_KEY)
        self.cartesia_client = Cartesia(api_key=CARTESIA_API_KEY)
        self.gemini_model = genai.GenerativeModel("gemini-1.5-flash")
        
        # Connection management
        self.deepgram_connection = None
        
        # State management
        self.is_ai_responding = False
        self.is_user_speaking = False
        self.current_llm_task: Optional[asyncio.Task] = None
        self.current_tts_tasks: List[asyncio.Task] = []
        
        # Conversation memory (last 5 messages)
        self.conversation_history = []
        
        # Cartesia voice configuration
        self.voice_id = "95d51f79-c397-46f9-b49a-23763d3eaa2d"  # Professional voice
        
    async def start_deepgram_connection(self):
        """Initialize real Deepgram streaming connection"""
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
            
            # Create real Deepgram connection
            self.deepgram_connection = self.deepgram_client.listen.asynclive.v("1")
            
            # Set up real event handlers
            self.deepgram_connection.on("Results", self._on_deepgram_transcript)
            self.deepgram_connection.on("error", self._on_deepgram_error)
            
            # Start real connection
            await self.deepgram_connection.start()
            logger.info("Real Deepgram connection established")
            
        except Exception as e:
            logger.error(f"Failed to start real Deepgram connection: {e}")
            await self._send_event("error", f"Speech recognition initialization failed: {str(e)}")
    
    async def _on_deepgram_transcript(self, *args, **kwargs):
        """Handle real Deepgram transcript events"""
        try:
            # Extract result from Deepgram callback
            result = args[1] if len(args) > 1 else kwargs.get('result')
            if not result or not hasattr(result, 'channel'):
                return
                
            sentence = result.channel.alternatives[0].transcript
            if not sentence:
                return
            
            if result.is_final:
                # Final transcript - trigger real AI response
                await self._send_event("transcript_final", sentence)
                if sentence.strip():
                    # User finished speaking - start real AI response
                    await self._handle_user_input(sentence)
            else:
                # Partial transcript - show live in input box
                await self._send_event("transcript_partial", sentence)
                
        except Exception as e:
            logger.error(f"Real transcript processing error: {e}")
    
    async def _on_deepgram_error(self, *args, **kwargs):
        """Handle real Deepgram errors"""
        error = args[1] if len(args) > 1 else kwargs.get('error', 'Unknown error')
        logger.error(f"Real Deepgram error: {error}")
        await self._send_event("error", f"Speech recognition error: {str(error)}")
    
    async def _handle_user_input(self, text: str):
        """Process user input with real AI response"""
        try:
            # If AI is currently responding, interrupt it
            if self.is_ai_responding:
                await self._interrupt_ai()
            
            # Add user message to conversation history
            self.conversation_history.append({"role": "user", "content": text})
            
            # Keep only last 5 messages for context
            if len(self.conversation_history) > 10:  # 5 user + 5 assistant
                self.conversation_history = self.conversation_history[-10:]
            
            # Start real AI response generation (non-blocking)
            self.current_llm_task = asyncio.create_task(self._stream_real_ai_response(text))
            
        except Exception as e:
            logger.error(f"Error handling user input: {e}")
            await self._send_event("error", f"Processing error: {str(e)}")
    
    async def _stream_real_ai_response(self, user_text: str):
        """Stream real AI response using Gemini 1.5 Flash"""
        self.is_ai_responding = True
        
        try:
            # Create conversation context for Gemini
            conversation_context = self._build_conversation_context()
            
            # Enhanced prompt with conversation memory
            enhanced_prompt = f"""You are an expert AI career mentor. Provide helpful, conversational guidance about careers, skills, interviews, and professional development. Keep responses concise but informative (2-3 sentences max). Be natural and conversational.

Conversation history:
{conversation_context}

Current user question: {user_text}

Provide a helpful, specific response based on their question and conversation context."""
            
            # Start real Gemini streaming
            response = self.gemini_model.generate_content(
                enhanced_prompt,
                stream=True,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=200,  # Keep responses concise
                )
            )
            
            full_response = ""
            current_chunk = ""
            
            # Process real streaming chunks from Gemini
            for chunk in response:
                if not self.is_ai_responding:  # Check for interruption
                    break
                
                if hasattr(chunk, 'text') and chunk.text:
                    text_chunk = chunk.text
                    full_response += text_chunk
                    current_chunk += text_chunk
                    
                    # Send real text chunk immediately to frontend
                    await self._send_event("ai_text_chunk", text_chunk)
                    
                    # Check for sentence boundaries for real TTS
                    if any(punct in text_chunk for punct in ['. ', '! ', '? ', '\n']) or len(current_chunk) > 50:
                        if current_chunk.strip():
                            # Start real TTS for this chunk (parallel execution)
                            tts_task = asyncio.create_task(self._generate_real_tts(current_chunk))
                            self.current_tts_tasks.append(tts_task)
                        current_chunk = ""
            
            # Handle remaining text with real TTS
            if current_chunk.strip() and self.is_ai_responding:
                tts_task = asyncio.create_task(self._generate_real_tts(current_chunk))
                self.current_tts_tasks.append(tts_task)
            
            # Add to conversation history
            if self.is_ai_responding and full_response.strip():
                self.conversation_history.append({"role": "assistant", "content": full_response})
            
        except asyncio.CancelledError:
            logger.info("Real AI response generation cancelled")
        except Exception as e:
            logger.error(f"Real AI response error: {e}")
            await self._send_event("error", f"AI response error: {str(e)}")
        finally:
            # Wait for real TTS tasks to complete
            if self.current_tts_tasks:
                await asyncio.gather(*self.current_tts_tasks, return_exceptions=True)
                self.current_tts_tasks.clear()
            
            self.is_ai_responding = False
    
    def _build_conversation_context(self) -> str:
        """Build conversation context from history"""
        if not self.conversation_history:
            return "No previous conversation."
        
        context_lines = []
        for msg in self.conversation_history[-6:]:  # Last 3 exchanges
            role = "User" if msg["role"] == "user" else "Assistant"
            context_lines.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_lines)
    
    async def _generate_real_tts(self, text: str):
        """Generate real TTS using Cartesia API"""
        try:
            # Clean text for TTS
            clean_text = clean_text_for_tts(text)
            if not clean_text or len(clean_text.strip()) < 3:
                return
            
            # Generate real audio using Cartesia streaming
            response = self.cartesia_client.tts.sse(
                model_id="sonic-english",
                transcript=clean_text,
                voice_id=self.voice_id,
                stream=True,
                output_format={
                    "container": "raw",
                    "encoding": "pcm_s16le",
                    "sample_rate": 44100,
                }
            )
            
            # Stream real audio chunks
            for event in response:
                if not self.is_ai_responding:  # Check for interruption
                    break
                
                if "audio" in event:
                    # Encode real audio data
                    audio_b64 = base64.b64encode(event["audio"]).decode()
                    
                    # Send real audio chunk immediately
                    await self._send_event("ai_audio_chunk", audio_b64)
            
        except Exception as e:
            logger.error(f"Real TTS generation error: {e}")
    
    async def _interrupt_ai(self):
        """Interrupt real AI generation and TTS"""
        self.is_ai_responding = False
        
        # Cancel real LLM task
        if self.current_llm_task and not self.current_llm_task.done():
            self.current_llm_task.cancel()
        
        # Cancel real TTS tasks
        for task in self.current_tts_tasks:
            if not task.done():
                task.cancel()
        self.current_tts_tasks.clear()
        
        # Notify frontend to stop audio
        await self._send_event("interrupt", "AI interrupted")
        logger.info("Real AI response interrupted")
    
    async def process_real_audio_chunk(self, audio_data: bytes):
        """Process real incoming audio from user"""
        if self.deepgram_connection:
            try:
                # Send real audio to Deepgram
                await self.deepgram_connection.send(audio_data)
            except Exception as e:
                logger.error(f"Error sending real audio to Deepgram: {e}")
    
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
    
    async def close(self):
        """Clean up real resources"""
        self.is_ai_responding = False
        
        # Cancel real tasks
        if self.current_llm_task and not self.current_llm_task.done():
            self.current_llm_task.cancel()
        
        for task in self.current_tts_tasks:
            if not task.done():
                task.cancel()
        
        # Close real Deepgram connection
        if self.deepgram_connection:
            try:
                await self.deepgram_connection.finish()
            except:
                pass
        
        logger.info("Real streaming mentor session closed")

@router.websocket("/ws/mentor")
async def real_streaming_mentor_websocket(websocket: WebSocket):
    """Real streaming AI Mentor WebSocket endpoint"""
    await websocket.accept()
    session = RealStreamingMentorSession(websocket)
    
    try:
        # Initialize real Deepgram connection
        await session.start_deepgram_connection()
        
        # Send ready signal
        await session._send_event("ready", "Real streaming AI Mentor ready")
        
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
                    # Process real streaming audio
                    audio_bytes = base64.b64decode(data["data"])
                    await session.process_real_audio_chunk(audio_bytes)
                
                elif message_type == "text_message":
                    # Handle real text input
                    text = data["data"]
                    await session.handle_text_message(text)
                
                elif message_type == "interrupt":
                    # Handle real user interrupt
                    await session.handle_interrupt()
                
                elif message_type == "start_listening":
                    # Start real audio streaming
                    await session.start_deepgram_connection()
                
                elif message_type == "stop_listening":
                    # Stop real audio streaming
                    if session.deepgram_connection:
                        await session.deepgram_connection.finish()
                        session.deepgram_connection = None
                
            except json.JSONDecodeError:
                await session._send_event("error", "Invalid JSON format")
            except Exception as e:
                logger.error(f"Real message processing error: {e}")
                await session._send_event("error", f"Message processing error: {str(e)}")
    
    except WebSocketDisconnect:
        logger.info("Real WebSocket disconnected")
    except Exception as e:
        logger.error(f"Real WebSocket error: {e}")
    finally:
        await session.close()