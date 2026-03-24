import os
import json
import asyncio
import logging
import re
from typing import Optional, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import aiohttp
from dotenv import load_dotenv

dotenv_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path)

logger = logging.getLogger(__name__)
router = APIRouter()

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "mistral"


class OllamaStreamingSession:
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.current_task: Optional[asyncio.Task] = None
        self.conversation_history = []
        self.active_task_id = 0  # increments each new request

    async def handle_text_message(self, text: str):
        # Cancel any running task
        if self.current_task and not self.current_task.done():
            self.current_task.cancel()
            try:
                await self.current_task
            except asyncio.CancelledError:
                pass

        self.conversation_history.append({"role": "user", "content": text})
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

        # Assign a unique ID to this task
        self.active_task_id += 1
        task_id = self.active_task_id
        self.current_task = asyncio.create_task(
            self._stream_response(text, task_id)
        )

    async def _stream_response(self, user_text: str, task_id: int):
        full_response = ""
        try:
            context = self._build_context()
            prompt = f"""You are an expert AI career mentor. Give detailed, helpful answers about careers, skills, interviews, and technical topics. Include practical examples and resources (courses, links, tools) when relevant.

Conversation so far:
{context}

User: {user_text}

Answer:"""

            logger.info(f"[task {task_id}] Sending to Ollama: {user_text[:60]}...")

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": True},
                    timeout=aiohttp.ClientTimeout(total=300)
                ) as resp:
                    if resp.status != 200:
                        await self._send("error", f"Ollama error {resp.status}")
                        return

                    logger.info(f"[task {task_id}] Streaming started")
                    async for raw_line in resp.content:
                        # If a newer task has started, stop this one
                        if task_id != self.active_task_id:
                            logger.info(f"[task {task_id}] Superseded by newer task, stopping")
                            return

                        line = raw_line.decode("utf-8").strip()
                        if not line:
                            continue
                        try:
                            chunk = json.loads(line)
                            token = chunk.get("response", "")
                            if token:
                                full_response += token
                                await self._send("ai_text_chunk", token)
                        except json.JSONDecodeError:
                            continue

            logger.info(f"[task {task_id}] Done. {len(full_response)} chars")

            if full_response.strip():
                self.conversation_history.append(
                    {"role": "assistant", "content": full_response}
                )
                await self._send("ai_response_complete", "done")
            else:
                await self._send("error", "Empty response from Ollama — is the model loaded?")

        except asyncio.CancelledError:
            logger.info(f"[task {task_id}] Cancelled")
        except Exception as e:
            logger.error(f"[task {task_id}] Error: {e}", exc_info=True)
            await self._send("error", str(e))

    def _build_context(self) -> str:
        if not self.conversation_history:
            return "(none)"
        lines = []
        for m in self.conversation_history[-8:]:
            role = "User" if m["role"] == "user" else "Assistant"
            lines.append(f"{role}: {m['content'][:300]}")
        return "\n".join(lines)

    async def _send(self, event_type: str, data: Any):
        try:
            await self.websocket.send_json({"type": event_type, "data": data})
        except Exception:
            pass

    async def close(self):
        if self.current_task and not self.current_task.done():
            self.current_task.cancel()
            try:
                await self.current_task
            except asyncio.CancelledError:
                pass


@router.websocket("/ws/mentor")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    session = OllamaStreamingSession(websocket)
    await session._send("ready", "AI Mentor ready (Ollama Mistral)")

    try:
        while True:
            msg = await websocket.receive()
            if msg["type"] == "websocket.disconnect":
                break
            try:
                data = json.loads(msg["text"])
                if data.get("type") == "text_message":
                    await session.handle_text_message(data["data"])
                elif data.get("type") == "interrupt":
                    if session.current_task and not session.current_task.done():
                        session.current_task.cancel()
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        pass
    finally:
        await session.close()
