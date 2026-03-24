import os
import json
import asyncio
import logging
import base64
import re
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)
router = APIRouter()

# Real API Configuration - Load from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    logger.error("GEMINI_API_KEY not found in environment variables")
    raise ValueError("GEMINI_API_KEY environment variable is required")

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
        
        # Real Gemini model - use gemini-2.5-flash (latest available)
        self.gemini_model = genai.GenerativeModel("gemini-2.5-flash")
        
        # State management
        self.is_ai_responding = False
        self.current_llm_task: Optional[asyncio.Task] = None
        self.current_tts_tasks: List[asyncio.Task] = []
        
        # Conversation memory (last 10 messages)
        self.conversation_history = []
        
    async def handle_user_input(self, text: str):
        """Process user input with real AI response"""
        try:
            # If AI is currently responding, interrupt it
            if self.is_ai_responding:
                await self._interrupt_ai()
            
            # Add user message to conversation history
            self.conversation_history.append({"role": "user", "content": text})
            
            # Keep only last 10 messages for context
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]
            
            # Start real AI response generation (non-blocking)
            self.current_llm_task = asyncio.create_task(self._stream_real_ai_response(text))
            
        except Exception as e:
            logger.error(f"Error handling user input: {e}")
            await self._send_event("error", f"Processing error: {str(e)}")
    
    async def _stream_real_ai_response(self, user_text: str):
        """Stream real AI response using Gemini 2.5 Flash - ULTRA LOW LATENCY"""
        self.is_ai_responding = True
        full_response = ""
        
        try:
            # Create conversation context for Gemini
            conversation_context = self._build_conversation_context()
            
            # Enhanced prompt with conversation memory - DETAILED RESPONSES WITH RESOURCES
            enhanced_prompt = f"""You are an expert AI career mentor and professional advisor. Provide comprehensive, detailed, and helpful guidance about careers, skills, interviews, professional development, and technical topics.

IMPORTANT: Give DETAILED, THOROUGH answers. Don't be brief. Provide:
- Multiple perspectives and insights
- Practical examples and actionable advice
- Step-by-step guidance when relevant
- Real-world context and scenarios
- Comprehensive explanations

RESOURCES: When relevant to the query, include helpful resources, links, and recommendations:
- For learning topics: Include recommended courses, books, tutorials, and platforms (Udemy, Coursera, YouTube channels, etc.)
- For interview prep: Include interview preparation resources and platforms
- For career advice: Include relevant career development resources
- For technical topics: Include documentation links, GitHub repos, and learning resources
- Format resources as: "Resource: [Name] - [URL]" (use full URLs with all query parameters)
- For YouTube playlists, use full URL: https://www.youtube.com/playlist?list=PLAYLIST_ID
- IMPORTANT: Always include complete URLs with query parameters intact

Conversation history:
{conversation_context}

Current user question: {user_text}

Provide a detailed, comprehensive response based on their question and conversation context. Include relevant resources and links when applicable."""
            
            # Start real Gemini streaming with HIGHER token limit
            response = self.gemini_model.generate_content(
                enhanced_prompt,
                stream=True,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=2000,  # Detailed responses
                    top_p=0.95,
                    top_k=40
                )
            )
            
            chunk_count = 0
            
            # Process real streaming chunks from Gemini - ZERO BUFFERING
            for chunk in response:
                if not self.is_ai_responding:  # Check for interruption
                    logger.info(f"AI response interrupted. Sent {len(full_response)} chars")
                    break
                
                if hasattr(chunk, 'text') and chunk.text:
                    text_chunk = chunk.text
                    full_response += text_chunk
                    chunk_count += 1
                    
                    # Send IMMEDIATELY with zero delay
                    await self._send_event("ai_text_chunk", text_chunk)
                    logger.debug(f"Sent chunk {chunk_count}: {len(text_chunk)} chars, total: {len(full_response)}")
                    
                    # Yield control to allow other tasks to run
                    if chunk_count % 5 == 0:
                        await asyncio.sleep(0)
            
            logger.info(f"Streaming complete. Total response: {len(full_response)} chars in {chunk_count} chunks")
            
            # Add to conversation history
            if full_response.strip():
                self.conversation_history.append({"role": "assistant", "content": full_response})
                # Send completion event
                await self._send_event("ai_response_complete", "Response complete")
                logger.info("Response complete event sent")
            else:
                logger.warning("Empty response received from Gemini")
            
        except asyncio.CancelledError:
            logger.info("Real AI response generation cancelled")
        except Exception as e:
            logger.error(f"Real AI response error: {e}", exc_info=True)
            await self._send_event("error", f"AI response error: {str(e)}")
        finally:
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
    
    async def _generate_mock_tts(self, text: str):
        """TTS disabled - text-only streaming"""
        # No TTS - text only mode
        pass
    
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
    
    async def handle_text_message(self, text: str):
        """Handle direct text input from user"""
        await self.handle_user_input(text)
    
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
        
        logger.info("Real streaming mentor session closed")

@router.websocket("/ws/mentor")
async def real_streaming_mentor_websocket(websocket: WebSocket):
    """Real streaming AI Mentor WebSocket endpoint"""
    await websocket.accept()
    session = RealStreamingMentorSession(websocket)
    
    try:
        # Send ready signal
        await session._send_event("ready", "Real streaming AI Mentor ready (Gemini 2.5 Flash)")
        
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
                    # For now, simulate transcript from audio (ready for real Deepgram)
                    await asyncio.sleep(0.1)
                    await session._send_event("transcript_partial", "Speaking...")
                
                elif message_type == "text_message":
                    # Handle real text input
                    text = data["data"]
                    await session.handle_text_message(text)
                
                elif message_type == "interrupt":
                    # Handle real user interrupt
                    await session.handle_interrupt()
                
                elif message_type == "start_listening":
                    # Acknowledge listening start (ready for real Deepgram)
                    await session._send_event("ready", "Listening started (ready for Deepgram)")
                
                elif message_type == "stop_listening":
                    # Acknowledge listening stop
                    await session._send_event("ready", "Listening stopped")
                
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