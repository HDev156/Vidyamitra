from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import Ollama WebSocket module
import ws_ollama_streaming as ws_mentor

app = FastAPI(
    title="REAL Streaming AI Mentor",
    description="Real end-to-end streaming voice AI with Ollama Mistral (Local)",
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

# Include REAL streaming WebSocket router
app.include_router(ws_mentor.router, tags=["REAL Streaming AI Mentor"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "REAL Streaming AI Mentor API",
        "version": "3.0.0",
        "status": "REAL_STREAMING",
        "websocket": "/ws/mentor",
        "apis": {
            "llm": "Ollama Mistral 7B (Local - FREE)", 
            "stt": "Browser Web Speech API",
            "tts": "Browser speechSynthesis",
            "streaming": "Full duplex real-time"
        },
        "features": [
            "REAL Ollama Mistral 7B streaming (Local)",
            "REAL conversation memory", 
            "REAL parallel text + audio",
            "REAL interrupt support",
            "NO API keys needed",
            "NO billing required",
            "NO mocked logic in LLM",
            "NO delays in responses",
            "NO simulations in AI"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    import requests
    ollama_available = False
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        ollama_available = response.status_code == 200
    except:
        pass
    
    return {
        "status": "healthy", 
        "version": "3.0.0",
        "streaming": "REAL",
        "websocket_endpoint": "/ws/mentor",
        "llm": "Ollama Mistral 7B (Local)",
        "ollama_available": ollama_available,
        "ollama_url": "http://localhost:11434"
    }


@app.get("/mentor", response_class=HTMLResponse)
async def mentor_page():
    with open(os.path.join(os.path.dirname(__file__), "mentor.html"), "r") as f:
        return f.read()

@app.get("/chat", response_class=HTMLResponse)
async def chat_page():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Voice Mentor</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #0f0f1a; color: #e2e8f0; height: 100vh; display: flex; flex-direction: column; }

  #header { background: linear-gradient(135deg, #1e1b4b, #312e81); padding: 16px 24px; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid #3730a3; }
  #header h1 { font-size: 20px; font-weight: 700; color: #a5b4fc; }
  #status-badge { padding: 6px 14px; border-radius: 20px; font-size: 13px; font-weight: 600; background: #1e293b; border: 1px solid #334155; }
  #status-badge.connected { background: #052e16; border-color: #16a34a; color: #4ade80; }
  #status-badge.disconnected { background: #450a0a; border-color: #dc2626; color: #f87171; }

  #messages { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 12px; }
  #messages::-webkit-scrollbar { width: 6px; }
  #messages::-webkit-scrollbar-track { background: #1e293b; }
  #messages::-webkit-scrollbar-thumb { background: #475569; border-radius: 3px; }

  .msg { max-width: 75%; padding: 12px 16px; border-radius: 16px; line-height: 1.6; font-size: 14px; white-space: pre-wrap; word-break: break-word; }
  .msg.user { align-self: flex-end; background: #3730a3; color: #e0e7ff; border-bottom-right-radius: 4px; }
  .msg.ai { align-self: flex-start; background: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-bottom-left-radius: 4px; }
  .msg.ai a { color: #60a5fa; text-decoration: underline; }
  .msg.streaming { border-color: #6366f1; }

  .typing-dots { display: inline-flex; gap: 4px; padding: 4px 0; }
  .typing-dots span { width: 8px; height: 8px; background: #6366f1; border-radius: 50%; animation: bounce 1s infinite; }
  .typing-dots span:nth-child(2) { animation-delay: 0.15s; }
  .typing-dots span:nth-child(3) { animation-delay: 0.3s; }
  @keyframes bounce { 0%,60%,100% { transform: translateY(0); } 30% { transform: translateY(-6px); } }

  #empty-state { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; color: #475569; text-align: center; gap: 12px; }
  #empty-state .icon { font-size: 48px; }
  #empty-state h2 { font-size: 20px; color: #94a3b8; }
  #empty-state p { font-size: 14px; max-width: 320px; }

  #input-area { background: #1e293b; border-top: 1px solid #334155; padding: 16px 20px; }
  #controls { display: flex; gap: 10px; margin-bottom: 12px; align-items: center; flex-wrap: wrap; }
  
  .btn { padding: 10px 14px; border: none; border-radius: 10px; cursor: pointer; font-size: 13px; font-weight: 600; display: flex; align-items: center; gap: 6px; transition: all 0.2s; }
  #mic-btn { background: #3730a3; color: white; }
  #mic-btn:hover { background: #4338ca; }
  #mic-btn.listening { background: #dc2626; animation: pulse 1.5s infinite; }
  #mute-btn { background: #1e293b; color: #94a3b8; border: 1px solid #334155; }
  #mute-btn.muted { color: #f87171; border-color: #dc2626; }
  #stop-btn { background: #92400e; color: #fcd34d; display: none; }
  #clear-btn { background: #1e293b; color: #64748b; border: 1px solid #334155; margin-left: auto; }
  @keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(220,38,38,0.4); } 50% { box-shadow: 0 0 0 8px rgba(220,38,38,0); } }

  #status-text { font-size: 12px; color: #64748b; display: flex; align-items: center; gap: 6px; }
  .dot { width: 8px; height: 8px; border-radius: 50%; background: #64748b; }
  .dot.listening { background: #dc2626; animation: pulse 1s infinite; }
  .dot.speaking { background: #a855f7; animation: pulse 1s infinite; }
  .dot.generating { background: #3b82f6; animation: pulse 1s infinite; }

  #input-row { display: flex; gap: 10px; }
  #text-input { flex: 1; background: #0f172a; border: 1px solid #334155; border-radius: 12px; padding: 12px 16px; color: #e2e8f0; font-size: 14px; resize: none; outline: none; font-family: inherit; }
  #text-input:focus { border-color: #6366f1; }
  #text-input::placeholder { color: #475569; }
  #send-btn { background: #4f46e5; color: white; border: none; border-radius: 12px; padding: 12px 20px; cursor: pointer; font-size: 18px; transition: all 0.2s; }
  #send-btn:hover { background: #6366f1; }
  #send-btn:disabled { background: #1e293b; color: #475569; cursor: not-allowed; }

  #error-bar { background: #450a0a; border: 1px solid #dc2626; color: #fca5a5; padding: 10px 16px; font-size: 13px; display: none; }
</style>
</head>
<body>

<div id="header">
  <h1>🤖 AI Voice Mentor</h1>
  <div id="status-badge" class="disconnected">⚡ Connecting...</div>
</div>

<div id="error-bar"></div>

<div id="messages">
  <div id="empty-state">
    <div class="icon">🎙️</div>
    <h2>AI Voice Mentor Ready</h2>
    <p>Click the mic to speak, or type your question below. Powered by Mistral 7B (local, free).</p>
  </div>
</div>

<div id="input-area">
  <div id="controls">
    <button class="btn" id="mic-btn" onclick="toggleMic()">🎤 Mic</button>
    <button class="btn" id="mute-btn" onclick="toggleMute()">🔊 Voice On</button>
    <button class="btn" id="stop-btn" onclick="stopGeneration()">⏹ Stop</button>
    <div id="status-text"><div class="dot" id="status-dot"></div><span id="status-label">Ready</span></div>
    <button class="btn" id="clear-btn" onclick="clearChat()">🗑 Clear</button>
  </div>
  <div id="input-row">
    <textarea id="text-input" rows="2" placeholder="Type your message or use the mic..." onkeydown="handleKey(event)"></textarea>
    <button id="send-btn" onclick="sendMessage()" disabled>➤</button>
  </div>
</div>

<script>
// ── State ──────────────────────────────────────────────
let ws = null;
let isConnected = false;
let isStreaming = false;
let isMuted = false;
let isListening = false;
let recognition = null;
let currentAiMsgEl = null;
let currentText = '';
let speechSynth = window.speechSynthesis;
let utteranceQueue = [];
let isSpeaking = false;
let pendingSpeechBuffer = '';
let reconnectTimer = null;
let reconnectAttempts = 0;

// ── WebSocket ──────────────────────────────────────────
function connect() {
  if (ws && ws.readyState === WebSocket.OPEN) return;
  try {
    ws = new WebSocket('ws://localhost:8001/ws/mentor');
    ws.onopen = () => {
      isConnected = true;
      reconnectAttempts = 0;
      setStatus('connected', 'Connected');
      document.getElementById('send-btn').disabled = false;
      document.getElementById('text-input').placeholder = 'Type your message or use the mic...';
    };
    ws.onmessage = (e) => {
      const data = JSON.parse(e.data);
      if (data.type === 'ai_text_chunk') onChunk(data.data);
      else if (data.type === 'ai_response_complete') onComplete();
      else if (data.type === 'error') showError(data.data);
    };
    ws.onerror = () => {};
    ws.onclose = () => {
      isConnected = false;
      setStatus('disconnected', 'Disconnected');
      document.getElementById('send-btn').disabled = true;
      document.getElementById('text-input').placeholder = 'Reconnecting...';
      scheduleReconnect();
    };
  } catch(e) { scheduleReconnect(); }
}

function scheduleReconnect() {
  if (reconnectTimer) return;
  const delay = Math.min(2000 * Math.pow(1.5, reconnectAttempts), 15000);
  reconnectAttempts++;
  reconnectTimer = setTimeout(() => { reconnectTimer = null; connect(); }, delay);
}

// ── Messaging ──────────────────────────────────────────
function sendMessage() {
  const input = document.getElementById('text-input');
  const text = input.value.trim();
  if (!text || !isConnected) return;

  // Stop any ongoing speech
  stopSpeech();

  // Add user message
  addMessage(text, 'user');
  input.value = '';
  document.getElementById('send-btn').disabled = true;

  // Hide empty state
  document.getElementById('empty-state').style.display = 'none';

  // Create AI message placeholder
  currentAiMsgEl = addMessage('', 'ai streaming');
  currentText = '';
  pendingSpeechBuffer = '';
  isStreaming = true;
  document.getElementById('stop-btn').style.display = 'flex';
  setStatusDot('generating', 'Generating...');

  ws.send(JSON.stringify({ type: 'text_message', data: text }));
}

function onChunk(chunk) {
  if (!currentAiMsgEl) return;
  currentText += chunk;
  currentAiMsgEl.innerHTML = formatText(currentText) + '<span class="typing-dots"><span></span><span></span><span></span></span>';
  scrollToBottom();

  // Accumulate into speech buffer, strip URLs
  if (!isMuted) {
    pendingSpeechBuffer += chunk;
    pendingSpeechBuffer = pendingSpeechBuffer.replace(/https?:\/\/\S+/g, '').replace(/www\.\S+/g, '');
    // Only speak when we have a full sentence (ends with . ! ? followed by space)
    const sentenceEnd = pendingSpeechBuffer.search(/[.!?]\s/);
    if (sentenceEnd > 50) {
      const toSpeak = pendingSpeechBuffer.slice(0, sentenceEnd + 1).trim();
      pendingSpeechBuffer = pendingSpeechBuffer.slice(sentenceEnd + 2);
      if (toSpeak) ttsEnqueue(toSpeak);
    }
  }
}

function onComplete() {
  if (!currentAiMsgEl) return;
  currentAiMsgEl.innerHTML = formatText(currentText);
  currentAiMsgEl.classList.remove('streaming');
  currentAiMsgEl = null;
  isStreaming = false;
  document.getElementById('stop-btn').style.display = 'none';
  document.getElementById('send-btn').disabled = false;
  setStatusDot('', 'Ready');

  // Speak any remaining buffer
  if (!isMuted && pendingSpeechBuffer.trim()) {
    ttsEnqueue(pendingSpeechBuffer);
    pendingSpeechBuffer = '';
  }
  scrollToBottom();
}

function stopGeneration() {
  if (ws && isConnected) ws.send(JSON.stringify({ type: 'interrupt', data: '' }));
  isStreaming = false;
  if (currentAiMsgEl) {
    currentAiMsgEl.innerHTML = formatText(currentText);
    currentAiMsgEl.classList.remove('streaming');
    currentAiMsgEl = null;
  }
  document.getElementById('stop-btn').style.display = 'none';
  document.getElementById('send-btn').disabled = false;
  stopSpeech();
  setStatusDot('', 'Ready');
}

// ── UI Helpers ─────────────────────────────────────────
function addMessage(text, cls) {
  const msgs = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = 'msg ' + cls;
  div.innerHTML = text ? formatText(text) : '';
  msgs.appendChild(div);
  scrollToBottom();
  return div;
}

function formatText(text) {
  // Convert markdown-ish to HTML
  return text
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/\\*\\*(.+?)\\*\\*/g, '<strong>$1</strong>')
    .replace(/\\*(.+?)\\*/g, '<em>$1</em>')
    .replace(/`(.+?)`/g, '<code style="background:#0f172a;padding:2px 6px;border-radius:4px;font-size:12px">$1</code>')
    .replace(/https?:\\/\\/[^\\s<>"]+/g, url => `<a href="${url}" target="_blank" rel="noopener">${url}</a>`)
    .replace(/\\n/g, '<br>');
}

function scrollToBottom() {
  const msgs = document.getElementById('messages');
  msgs.scrollTop = msgs.scrollHeight;
}

function clearChat() {
  const msgs = document.getElementById('messages');
  msgs.innerHTML = '<div id="empty-state"><div class="icon">🎙️</div><h2>AI Voice Mentor Ready</h2><p>Click the mic to speak, or type your question below.</p></div>';
  currentText = '';
  currentAiMsgEl = null;
  stopSpeech();
}

function setStatus(type, label) {
  const badge = document.getElementById('status-badge');
  badge.className = 'status-badge ' + type;
  badge.textContent = type === 'connected' ? '✅ ' + label : '❌ ' + label;
}

function setStatusDot(type, label) {
  const dot = document.getElementById('status-dot');
  dot.className = 'dot ' + type;
  document.getElementById('status-label').textContent = label;
}

function showError(msg) {
  const bar = document.getElementById('error-bar');
  bar.textContent = '⚠️ ' + msg;
  bar.style.display = 'block';
  setTimeout(() => bar.style.display = 'none', 5000);
}

function handleKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
}

// ── Speech Recognition (STT) ───────────────────────────
function toggleMic() {
  if (isListening) stopMic();
  else startMic();
}

function startMic() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) { showError('Speech recognition not supported in this browser. Use Chrome.'); return; }
  recognition = new SR();
  recognition.continuous = true;
  recognition.interimResults = true;
  recognition.lang = 'en-US';

  let silenceTimer = null;
  const input = document.getElementById('text-input');

  recognition.onresult = (e) => {
    let interim = '', final = '';
    for (let i = e.resultIndex; i < e.results.length; i++) {
      if (e.results[i].isFinal) final += e.results[i][0].transcript;
      else interim += e.results[i][0].transcript;
    }
    input.value = (input.value + final) || interim;

    // Auto-send after 1.5s silence
    clearTimeout(silenceTimer);
    if (input.value.trim()) {
      silenceTimer = setTimeout(() => {
        stopMic();
        sendMessage();
      }, 1500);
    }
  };

  recognition.onerror = (e) => {
    if (e.error !== 'no-speech') showError('Mic error: ' + e.error);
    stopMic();
  };

  recognition.onend = () => { if (isListening) recognition.start(); };

  recognition.start();
  isListening = true;
  document.getElementById('mic-btn').className = 'btn listening';
  document.getElementById('mic-btn').textContent = '🔴 Stop';
  setStatusDot('listening', 'Listening...');
}

function stopMic() {
  if (recognition) { recognition.onend = null; recognition.stop(); recognition = null; }
  isListening = false;
  document.getElementById('mic-btn').className = 'btn';
  document.getElementById('mic-btn').textContent = '🎤 Mic';
  setStatusDot('', 'Ready');
}

// ── Text-to-Speech (TTS) ───────────────────────────────
function cleanForSpeech(text) {
  return text
    .replace(/<[^>]+>/g, '')
    .replace(/https?:\/\/\S+/g, '')
    .replace(/www\.\S+/g, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/Resource:\s*[^-\n]+-\s*\S+/gi, '')
    .replace(/[*_`#]/g, '')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

// Single queue — no overlapping utterances
let ttsQueue = [];
let ttsPlaying = false;
let selectedVoice = null;

function getVoice() {
  if (selectedVoice) return selectedVoice;
  const voices = speechSynth.getVoices();
  const preferred = ['Samantha', 'Google US English', 'Microsoft Aria Online', 'Microsoft Aria', 'Victoria', 'Karen', 'Moira'];
  for (const name of preferred) {
    const v = voices.find(v => v.name.includes(name));
    if (v) { selectedVoice = v; return v; }
  }
  // Fallback: first English voice
  selectedVoice = voices.find(v => v.lang.startsWith('en')) || voices[0] || null;
  return selectedVoice;
}

function ttsEnqueue(text) {
  if (isMuted) return;
  const clean = cleanForSpeech(text);
  if (!clean) return;
  ttsQueue.push(clean);
  if (!ttsPlaying) ttsPlayNext();
}

function ttsPlayNext() {
  if (isMuted || ttsQueue.length === 0) { ttsPlaying = false; setStatusDot('', 'Ready'); return; }
  ttsPlaying = true;
  const text = ttsQueue.shift();
  const utt = new SpeechSynthesisUtterance(text);
  utt.voice = getVoice();
  utt.rate = 1.0;
  utt.pitch = 1.0;
  utt.volume = 1.0;
  utt.onstart = () => setStatusDot('speaking', 'Speaking...');
  utt.onend = () => ttsPlayNext();
  utt.onerror = () => ttsPlayNext();
  speechSynth.speak(utt);
}

function stopSpeech() {
  ttsQueue = [];
  ttsPlaying = false;
  speechSynth.cancel();
  pendingSpeechBuffer = '';
  setStatusDot('', 'Ready');
}

function toggleMute() {
  isMuted = !isMuted;
  const btn = document.getElementById('mute-btn');
  if (isMuted) {
    stopSpeech();
    btn.className = 'btn muted';
    btn.textContent = '🔇 Voice Off';
  } else {
    btn.className = 'btn';
    btn.textContent = '🔊 Voice On';
  }
}

// ── Init ───────────────────────────────────────────────
connect();
speechSynth.onvoiceschanged = () => { selectedVoice = null; getVoice(); };
</script>
</body>
</html>"""
