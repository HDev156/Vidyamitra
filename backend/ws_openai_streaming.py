import os
import json
import asyncio
import logging
import re
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from dotenv import load_dotenv

# Load environment variables
import os
dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)

logger = logging.getLogger(__name__)
router = APIRouter()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

if not OPENAI_API_KEY:
    logger.error("OPENAI_API_KEY not found in environment variables")
    raise ValueError("OPENAI_API_KEY environment variable is required")

# Import OpenAI client only after API key is verified
try:
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    logger.info("OpenAI client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize OpenAI client: {e}")
    raise

def clean_text_for_tts(text: str) -> str:
    """Clean text for TTS - remove markdown and make speech-friendly"""
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'`(.*?)`', r'\1', text)
    text = re.sub(r'#{1,6}\s*', '', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', 
                  lambda m: f"{m.group(1)} at {m.group(2).replace('https://', '').replace('http://', '').replace('www.', '')}", 
                  text)
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

class OpenAIStreamingSession:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.is_ai_responding = False
        self.current_llm_task: Optional[asyncio.Task] = None
        self.conversation_history = []
        
    async def handle_user_input(self, text: str):
        """Process user input with OpenAI response"""
        try:
            if self.is_ai_responding:
                await self._interrupt_ai()
            
            self.conversation_history.append({"role": "user", "content": text})
            
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]
            
            self.current_llm_task = asyncio.create_task(self._stream_openai_response(text))
            
        except Exception as e:
            logger.error(f"Error handling user input: {e}")
            await self._send_event("error", f"Processing error: {str(e)}")
    
    async def _stream_openai_response(self, user_text: str):
        """Stream response using OpenAI API"""
        self.is_ai_responding = True
        full_response = ""
        
        try:
            # Build conversation context
            conversation_context = self._build_conversation_context()
            
            # Enhanced prompt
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
            
            # Stream from OpenAI
            with client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert AI career mentor and professional advisor."},
                    *self.conversation_history[:-1],  # Previous messages
                    {"role": "user", "content": enhanced_prompt}
                ],
                stream=True,
                temperature=0.7,
                max_tokens=2000
            ) as response:
                for chunk in response:
                    if not self.is_ai_responding:
                        logger.info(f"AI response interrupted. Sent {len(full_response)} chars")
                        break
                    
                    if chunk.choices[0].delta.content:
                        text_chunk = chunk.choices[0].delta.content
                        full_response += text_chunk
                        
                        # Send immediately
                        await self._send_event("ai_text_chunk", text_chunk)
                        logger.debug(f"Sent chunk: {len(text_chunk)} chars, total: {len(full_response)}")
            
            logger.info(f"Streaming complete. Total response: {len(full_response)} chars")
            
            # Add to history
            if full_response.strip():
                self.conversation_history.append({"role": "assistant", "content": full_response})
                await self._send_event("ai_response_complete", "Response complete")
                logger.info("Response complete event sent")
            else:
                logger.warning("Empty response received from OpenAI")
            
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
        for msg in self.conversation_history[-6:]:
            role = "User" if msg["role"] == "user" else "Assistant"
            context_lines.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_lines)
    
    async def _interrupt_ai(self):
        """Interrupt AI generation"""
        self.is_ai_responding = False
        
        if self.current_llm_task and not self.current_llm_task.done():
            self.current_llm_task.cancel()
        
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
        """Clean up resources"""
        self.is_ai_responding = False
        
        if self.current_llm_task and not self.current_llm_task.done():
            self.current_llm_task.cancel()
        
        logger.info("Real streaming mentor session closed")

@router.websocket("/ws/mentor")
async def openai_streaming_mentor_websocket(websocket: WebSocket):
    """OpenAI streaming AI Mentor WebSocket endpoint"""
    await websocket.accept()
    session = OpenAIStreamingSession(websocket)
    
    try:
        # Send ready signal
        await session._send_event("ready", "Real streaming AI Mentor ready (OpenAI GPT-4o-mini)")
        
        # Main message loop
        while True:
            try:
                message = await websocket.receive()
                
                if message["type"] == "websocket.disconnect":
                    break
                
                # Parse message
                data = json.loads(message["text"])
                message_type = data.get("type")
                
                if message_type == "text_message":
                    text = data["data"]
                    await session.handle_text_message(text)
                
                elif message_type == "interrupt":
                    await session.handle_interrupt()
                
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
