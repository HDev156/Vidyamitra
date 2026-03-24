import React, { useEffect, useRef, useState, Suspense, lazy, useCallback } from 'react'
import { Mic, MicOff, Send, Square, Volume2, VolumeX, Trash2 } from 'lucide-react'
import { Spotlight } from '@/components/ui/spotlight'
import { useSpeechToText } from '@/hooks/useSpeechToText'
import { useTextToSpeech } from '@/hooks/useTextToSpeech'
import { useAIChat } from '@/hooks/useAIChat'

const SplineScene = lazy(() => 
  import('@/components/ui/splite').then(m => ({ default: m.SplineScene })).catch(() => ({
    default: () => (
      <div style={{ 
        width: '100%', 
        height: '100%', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        flexDirection: 'column',
        gap: '16px'
      }}>
        <div style={{ fontSize: '120px', opacity: 0.6, animation: 'float 4s ease-in-out infinite' }}>
          🤖
        </div>
        <div style={{ 
          position: 'absolute', 
          bottom: '24px', 
          color: 'rgba(255,255,255,0.2)', 
          fontSize: '12px' 
        }}>
          AI Mentor · Mistral 7B
        </div>
        <style>{`
          @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-20px); }
          }
        `}</style>
      </div>
    )
  }))
)

export default function AIMentorNew() {
  console.log('AIMentorNew component rendering')
  
  const { transcript, isListening, startListening, stopListening, resetTranscript } = useSpeechToText()
  const { isSpeaking, isMuted, speak, toggleMute } = useTextToSpeech()
  const { messages, isLoading, isStreaming, error, sendMessage, stopGeneration, clearMessages, currentStreamingText } = useAIChat()

  const [input, setInput] = useState('')
  const [connected, setConnected] = useState(false)
  const lastSpokenRef = useRef('')
  const bottomRef = useRef<HTMLDivElement>(null)
  const lastFinalRef = useRef('')

  useEffect(() => {
    const check = () => fetch('http://localhost:8001/health').then(r => setConnected(r.ok)).catch(() => setConnected(false))
    check()
    const t = setInterval(check, 5000)
    return () => clearInterval(t)
  }, [])

  const handleSend = useCallback(async () => {
    // Determine what to send: use the input state or a provided text override
    const textToSend = input.trim()
    if (!textToSend || !connected) return
    
    await sendMessage(textToSend)
    setInput('')
    resetTranscript()
    lastSpokenRef.current = ''
    lastFinalRef.current = ''
  }, [input, connected, sendMessage, resetTranscript])

  useEffect(() => { 
    if (transcript) setInput(transcript) 
  }, [transcript])

  useEffect(() => {
    if (!transcript || !isListening || !connected) return
    
    // Auto-send after 1.5s of silence
    const timeout = setTimeout(() => {
      console.log('Auto-sending transcript due to silence...')
      handleSend()
      stopListening()
    }, 1500)
    
    return () => clearTimeout(timeout)
  }, [transcript, isListening, connected, handleSend, stopListening])
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, currentStreamingText])

  useEffect(() => {
    if (isStreaming && currentStreamingText && currentStreamingText !== lastSpokenRef.current) {
      const chunk = currentStreamingText.slice(lastSpokenRef.current.length)
      const clean = chunk.replace(/https?:\/\/\S+/g, '').trim()
      
      // Split into sentences for better TTS
      const sentences = clean.match(/[^.!?]+[.!?]+/g)
      if (sentences && sentences.length > 0) {
        sentences.forEach(sentence => {
          const trimmed = sentence.trim()
          if (trimmed.length > 10) {
            speak(trimmed)
          }
        })
        lastSpokenRef.current = currentStreamingText
      } else if (clean.length > 40) {
        // If no sentence boundary but enough text, speak it
        speak(clean)
        lastSpokenRef.current = currentStreamingText
      }
    }
  }, [currentStreamingText, isStreaming, speak])

  const handleKey = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() }
  }

  const toggleMic = () => isListening ? stopListening() : startListening()

  return (
    <div data-ai-mentor className="min-h-screen w-full bg-[#050508] flex items-center justify-center relative overflow-hidden">
      <Spotlight className="-top-40 left-0 md:left-60 md:-top-20" fill="white" />
      
      <div className="relative z-10 w-[96vw] max-w-[1100px] h-[88vh] rounded-[20px] border border-white/[0.07] bg-[rgba(10,10,20,0.97)] shadow-[0_30px_80px_rgba(0,0,0,0.8)] flex overflow-hidden">
        
        {/* LEFT */}
        <div className="flex-1 flex flex-col p-7 min-w-0">
          <div className="flex items-center justify-between mb-5 flex-shrink-0">
            <div>
              <h1 className="text-white text-2xl font-bold leading-none">AI Mentor</h1>
              <p className="text-white/30 text-xs mt-1">Powered by Mistral 7B · local & free</p>
            </div>
            <div className={`text-[11px] font-semibold px-3 py-1 rounded-full cursor-pointer whitespace-nowrap ${
              connected 
                ? 'bg-green-500/15 text-green-400 border border-green-500/30' 
                : 'bg-red-500/15 text-red-400 border border-red-500/30'
            }`}>
              ● {connected ? 'Connected' : 'Disconnected'}
            </div>
          </div>

          {error && (
            <div className="mb-3 px-3 py-2 rounded-lg bg-red-900/15 border border-red-500/30 text-red-300 text-sm">
              {error}
            </div>
          )}

          <div className="flex-1 overflow-y-auto flex flex-col gap-2.5 pr-1 mb-2.5 scrollbar-thin scrollbar-thumb-white/10">
            {messages.length === 0 && !isStreaming && (
              <div className="flex-1 flex flex-col items-center justify-center text-white/20 gap-2.5 text-center">
                <Mic size={40} />
                <span className="text-sm">Ask me anything — type or speak</span>
              </div>
            )}

            {messages.map(msg => (
              <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[85%] px-3.5 py-2.5 rounded-[14px] text-sm leading-relaxed whitespace-pre-wrap break-words ${
                  msg.role === 'user'
                    ? 'bg-[#6d28d9] text-white self-end'
                    : 'bg-white/[0.08] text-[#e2e8f0] border border-white/[0.08]'
                }`}>
                  {msg.content}
                  {!msg.isComplete && isStreaming && (
                    <span className="inline-block w-1.5 h-3.5 bg-[#8b5cf6] ml-1 align-middle animate-pulse" />
                  )}
                </div>
              </div>
            ))}

            <div ref={bottomRef} />
          </div>

          <div className="text-[11px] text-white/25 mb-2 flex-shrink-0 min-h-[16px] flex items-center gap-3">
            {isListening && <span className="text-red-400 flex items-center gap-1">● Listening</span>}
            {isSpeaking && <span className="text-purple-400 flex items-center gap-1">🔊 Speaking</span>}
            {isStreaming && <span className="text-blue-400 flex items-center gap-1">● Generating</span>}
          </div>

          <div className="flex gap-2 items-end flex-shrink-0">
            <textarea
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKey}
              rows={2}
              disabled={!connected}
              placeholder={connected ? 'Type or speak your message…' : 'Connecting…'}
              className="flex-1 resize-none rounded-xl px-3.5 py-2.5 bg-white/[0.07] border border-white/10 text-white text-sm outline-none placeholder-white/25 disabled:opacity-40"
            />
            <div className="flex flex-col gap-1.5">
              <button onClick={handleSend} disabled={!input.trim() || !connected}
                className="p-2.5 rounded-xl bg-[#7c3aed] text-white disabled:bg-white/10 disabled:cursor-not-allowed">
                <Send size={16} />
              </button>
              <button onClick={toggleMic}
                className={`p-2.5 rounded-xl text-white ${isListening ? 'bg-[#dc2626]' : 'bg-white/10'}`}>
                {isListening ? <MicOff size={16} /> : <Mic size={16} />}
              </button>
            </div>
          </div>

          <div className="flex gap-2 mt-2 flex-shrink-0">
            <button onClick={toggleMute} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white/[0.07] text-white/50 text-xs">
              {isMuted ? <VolumeX size={13} /> : <Volume2 size={13} />}
              {isMuted ? 'Muted' : 'Voice on'}
            </button>
            {isStreaming && (
              <button onClick={stopGeneration} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white/[0.07] text-orange-400 text-xs">
                <Square size={13} /> Stop
              </button>
            )}
            <button onClick={clearMessages} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white/[0.07] text-white/25 text-xs ml-auto">
              <Trash2 size={13} /> Clear
            </button>
          </div>
        </div>

        {/* RIGHT */}
        <div className="flex-1 flex items-center justify-center bg-black/30 border-l border-white/[0.06] relative overflow-hidden">
          <div className="absolute top-[-20%] left-[-10%] w-[60%] h-[60%] bg-[radial-gradient(ellipse,rgba(139,92,246,0.15)_0%,transparent_70%)] pointer-events-none rounded-full" />
          <Suspense fallback={
            <div style={{ 
              width: '100%', 
              height: '100%', 
              display: 'flex', 
              alignItems: 'center', 
              justifyContent: 'center',
              flexDirection: 'column',
              gap: '16px'
            }}>
              <div style={{ 
                width: 48, 
                height: 48, 
                border: '3px solid rgba(139,92,246,0.3)', 
                borderTopColor: '#8b5cf6', 
                borderRadius: '50%', 
                animation: 'spin 1s linear infinite' 
              }} />
              <div style={{ color: 'rgba(255,255,255,0.3)', fontSize: '13px' }}>Loading 3D scene...</div>
              <style>{`
                @keyframes spin {
                  0% { transform: rotate(0deg); }
                  100% { transform: rotate(360deg); }
                }
              `}</style>
            </div>
          }>
            <SplineScene 
              scene="https://prod.spline.design/kZDDjO5HuC9GJUM2/scene.splinecode"
              className="w-full h-full"
            />
          </Suspense>
        </div>

      </div>
    </div>
  )
}
