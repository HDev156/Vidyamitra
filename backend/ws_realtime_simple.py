import os
import json
import asyncio
import logging
import base64
import re
from typing import Optional, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
router = APIRouter()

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
        self.is_ai_speaking = False
        self.current_ai_task: Optional[asyncio.Task] = None
        self.current_tts_tasks = []
        self.chat_history = []
        
    async def handle_user_input(self, text: str):
        """Process user input and start AI response streaming"""
        try:
            # If AI is currently speaking, interrupt it
            if self.is_ai_speaking:
                await self._interrupt_ai()
            
            # Add user message to history
            self.chat_history.append({"role": "user", "content": text})
            
            # Start AI response generation (non-blocking)
            self.current_ai_task = asyncio.create_task(self._stream_ai_response(text))
            
        except Exception as e:
            logger.error(f"Error handling user input: {e}")
            await self._send_error(f"Processing error: {str(e)}")
    
    async def _stream_ai_response(self, user_text: str):
        """Stream AI response with parallel text and audio generation"""
        self.is_ai_speaking = True
        
        try:
            # Generate contextual AI response based on user input
            full_response = self._generate_contextual_response(user_text)
            
            # Split into words for streaming
            words = full_response.split()
            current_sentence = ""
            
            # Stream word by word
            for i, word in enumerate(words):
                if not self.is_ai_speaking:  # Check for interruption
                    break
                
                # Add word to current sentence
                if i == 0:
                    current_sentence = word
                    chunk = word
                else:
                    current_sentence += " " + word
                    chunk = " " + word
                
                # Send text chunk immediately
                await self._send_event("ai_text_chunk", chunk)
                
                # Check for sentence boundaries for TTS
                if word.endswith(('.', '!', '?')) or (i + 1) % 10 == 0:  # Every 10 words or sentence end
                    if current_sentence.strip():
                        # Start TTS for this sentence (parallel)
                        tts_task = asyncio.create_task(self._generate_tts_chunk(current_sentence))
                        self.current_tts_tasks.append(tts_task)
                    current_sentence = ""
                
                # Realistic streaming delay
                await asyncio.sleep(0.05)  # 50ms per word
            
            # Handle remaining text
            if current_sentence.strip() and self.is_ai_speaking:
                tts_task = asyncio.create_task(self._generate_tts_chunk(current_sentence))
                self.current_tts_tasks.append(tts_task)
            
            # Add to chat history
            if self.is_ai_speaking:
                self.chat_history.append({"role": "assistant", "content": full_response})
            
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
            
            # Simulate TTS processing time
            await asyncio.sleep(0.2)
            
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
        
        logger.info("Realtime mentor session closed")
    
    def _generate_contextual_response(self, user_text: str) -> str:
        """Generate contextual AI response based on user input"""
        user_lower = user_text.lower()
        
        # Programming/Technology Questions
        if any(keyword in user_lower for keyword in ['java', 'python', 'javascript', 'programming', 'code', 'coding']):
            if 'java' in user_lower:
                return """Great question about Java! Java is an excellent programming language to learn. Here's my recommendation: Start with the basics - understand object-oriented programming concepts like classes, objects, inheritance, and polymorphism. Practice with simple projects like a calculator or to-do list app. Use resources like Oracle's Java tutorials, Codecademy, or freeCodeCamp. Focus on building real projects to solidify your understanding. Java is widely used in enterprise applications, Android development, and web backends, so it's a valuable skill for your career."""
            
            elif 'python' in user_lower:
                return """Python is fantastic for beginners! It has clean, readable syntax and is incredibly versatile. Start with basic concepts like variables, loops, and functions. Then move to data structures like lists and dictionaries. Python is excellent for web development (Django/Flask), data science (pandas, numpy), automation, and AI/ML. I recommend starting with Python.org's tutorial, then building projects like a web scraper, data analyzer, or simple web app. The Python community is very supportive for learners."""
            
            elif any(word in user_lower for word in ['javascript', 'js', 'web development']):
                return """JavaScript is essential for modern web development! Start with vanilla JavaScript fundamentals - variables, functions, DOM manipulation, and event handling. Then learn ES6+ features like arrow functions, promises, and async/await. Build interactive web projects like a weather app or task manager. After mastering the basics, explore frameworks like React, Vue, or Angular. JavaScript opens doors to frontend development, backend (Node.js), and even mobile apps. Practice on platforms like freeCodeCamp or JavaScript30."""
            
            else:
                return """Programming is a fantastic career choice! The key to learning any programming language is consistent practice and building real projects. Start with fundamentals like variables, loops, and functions. Choose one language initially - Python for beginners, JavaScript for web development, or Java for enterprise applications. Build projects that interest you, join coding communities, and don't be afraid to make mistakes. The tech industry values problem-solving skills and continuous learning. What specific programming area interests you most?"""
        
        # Career Advice Questions
        elif any(keyword in user_lower for keyword in ['career', 'job', 'interview', 'resume', 'work', 'professional']):
            if any(word in user_lower for word in ['interview', 'interviews']):
                return """Interview preparation is crucial for career success! Here's my strategy: Research the company thoroughly - their mission, values, recent news, and the role requirements. Practice common questions like 'Tell me about yourself' and 'Why do you want this job?' Prepare specific examples using the STAR method (Situation, Task, Action, Result). For technical roles, practice coding problems on LeetCode or HackerRank. Prepare thoughtful questions to ask the interviewer. Practice mock interviews with friends or use platforms like Pramp. Remember, confidence comes from preparation!"""
            
            elif 'resume' in user_lower:
                return """A strong resume is your first impression! Keep it concise (1-2 pages), use a clean format, and tailor it to each job. Start with a compelling summary highlighting your key skills and achievements. Use action verbs and quantify your accomplishments with numbers when possible. Include relevant skills, education, and experience. For tech roles, showcase projects with links to GitHub or live demos. Avoid generic descriptions - be specific about your contributions and impact. Have others review it for feedback, and always proofread for errors."""
            
            elif any(word in user_lower for word in ['career change', 'switch careers']):
                return """Career transitions can be exciting opportunities! First, identify your transferable skills - project management, communication, problem-solving abilities often apply across industries. Research your target field thoroughly - required skills, typical career paths, and growth opportunities. Consider taking courses, earning certifications, or building a portfolio in your new field. Network with professionals in that industry through LinkedIn, meetups, or informational interviews. Start with side projects or volunteer work to gain experience. Be patient - career changes take time, but with dedication and strategic planning, you can successfully transition."""
            
            else:
                return """Career development is a continuous journey! Focus on building both technical and soft skills relevant to your field. Set clear short-term and long-term goals. Seek feedback regularly from supervisors and peers. Build a strong professional network through industry events, LinkedIn, and mentorship. Stay updated with industry trends and continuously learn new skills. Don't be afraid to take on challenging projects that stretch your abilities. Remember, career growth isn't always linear - lateral moves can provide valuable experience and open new opportunities."""
        
        # Learning and Education Questions
        elif any(keyword in user_lower for keyword in ['learn', 'study', 'education', 'course', 'tutorial', 'skill']):
            return """Learning new skills is essential in today's rapidly evolving job market! Here's my approach: Set specific, measurable learning goals. Use a mix of resources - online courses (Coursera, Udemy, edX), books, tutorials, and hands-on practice. Apply the 80/20 rule - focus on the 20% of concepts that will give you 80% of the results. Build projects to reinforce your learning. Join communities related to your field for support and networking. Schedule regular learning time and track your progress. Remember, consistency beats intensity - 30 minutes daily is better than cramming for hours once a week."""
        
        # Technology Trends Questions
        elif any(keyword in user_lower for keyword in ['ai', 'artificial intelligence', 'machine learning', 'ml', 'data science']):
            return """AI and machine learning are transforming every industry! To get started: Learn Python and key libraries like pandas, numpy, and scikit-learn. Understand statistics and linear algebra fundamentals. Take courses on platforms like Coursera (Andrew Ng's ML course is excellent) or edX. Practice with real datasets on Kaggle. Build projects like recommendation systems or predictive models. Stay updated with AI trends through research papers, blogs, and conferences. Consider specializing in areas like computer vision, NLP, or deep learning based on your interests. The field offers excellent career opportunities!"""
        
        # Soft Skills Questions
        elif any(keyword in user_lower for keyword in ['communication', 'leadership', 'teamwork', 'management']):
            return """Soft skills are just as important as technical skills for career success! For communication: Practice active listening, be clear and concise in your messages, and adapt your communication style to your audience. For leadership: Lead by example, delegate effectively, provide constructive feedback, and support your team's growth. For teamwork: Be collaborative, respect diverse perspectives, and contribute positively to team dynamics. Develop these skills through practice, feedback, and observing great leaders. Consider joining organizations like Toastmasters for public speaking or taking leadership courses."""
        
        # Salary and Compensation Questions
        elif any(keyword in user_lower for keyword in ['salary', 'pay', 'compensation', 'money', 'negotiate']):
            return """Salary negotiation is an important career skill! Research market rates using sites like Glassdoor, PayScale, or Levels.fyi. Consider the total compensation package - salary, benefits, stock options, vacation time, and growth opportunities. When negotiating: Be professional and data-driven, highlight your value and achievements, and be prepared to walk away if the offer doesn't meet your needs. Don't negotiate just salary - consider asking for additional vacation days, professional development budget, or flexible work arrangements. Remember, the worst they can say is no!"""
        
        # Remote Work Questions
        elif any(keyword in user_lower for keyword in ['remote', 'work from home', 'wfh', 'virtual']):
            return """Remote work has become increasingly common and offers great flexibility! To succeed remotely: Create a dedicated workspace, establish clear boundaries between work and personal time, and maintain regular communication with your team. Use productivity tools like Slack, Zoom, and project management software effectively. Stay proactive in your communication and don't hesitate to ask questions. Build relationships with colleagues through virtual coffee chats or team activities. Develop strong self-discipline and time management skills. Remote work can offer better work-life balance and access to global opportunities!"""
        
        # Networking Questions
        elif any(keyword in user_lower for keyword in ['network', 'networking', 'connections', 'linkedin']):
            return """Networking is crucial for career growth! Start by optimizing your LinkedIn profile with a professional photo, compelling headline, and detailed experience. Engage with others' content by commenting thoughtfully and sharing valuable insights. Attend industry events, meetups, and conferences - both virtual and in-person. Don't just collect contacts - build genuine relationships by offering help and value to others. Follow up with new connections within 24-48 hours. Join professional associations in your field. Remember, networking is about building mutually beneficial relationships, not just asking for favors."""
        
        # General Questions
        else:
            # Try to extract key topics from the question
            if len(user_text.strip()) < 10:
                return """I'd be happy to help you with career guidance! Could you tell me more about what specific area you'd like to discuss? I can provide advice on programming, career development, interview preparation, skill building, or any other professional topics you're interested in."""
            
            else:
                return f"""Thanks for your question about {user_text}. As your AI career mentor, I'm here to provide personalized guidance based on your specific needs. Whether you're looking to advance in your current role, switch careers, learn new skills, or navigate workplace challenges, I can help you develop a strategic approach. Could you share more details about your current situation and what specific outcomes you're hoping to achieve? This will help me provide more targeted advice for your career journey."""

@router.websocket("/ws/mentor")
async def realtime_mentor_websocket(websocket: WebSocket):
    """Real-time AI Mentor WebSocket endpoint"""
    await websocket.accept()
    session = RealtimeMentorSession(websocket)
    
    try:
        # Send ready signal
        await session._send_event("ready", "Real-time AI Mentor ready for conversation")
        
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
                    # For now, simulate transcript from audio
                    await asyncio.sleep(0.1)
                    await session._send_event("transcript_partial", "Speaking...")
                
                elif message_type == "text_message":
                    # Handle text input
                    text = data["data"]
                    await session.handle_text_message(text)
                
                elif message_type == "interrupt":
                    # Handle user interrupt
                    await session.handle_interrupt()
                
                elif message_type == "start_listening":
                    # Acknowledge listening start
                    await session._send_event("ready", "Listening started")
                
                elif message_type == "stop_listening":
                    # Acknowledge listening stop
                    await session._send_event("ready", "Listening stopped")
                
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