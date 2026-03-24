import React, { useRef, useEffect } from 'react'
import { Mic, MicOff, Send, Square, Volume2, VolumeX, Trash2 } from 'lucide-react'
import { cn } from '@/lib/utils'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
}

interface AIPromptBoxProps {
  messages: Message[]
  currentStreamingText: string
  isStreaming: boolean
  isLoading: boolean
  isListening: boolean
  isSpeaking: boolean
  isMuted: boolean
  isConnected: boolean
  inputValue: string
  onInputChange: (val: string) => void
  onSend: () => void
  onToggleMic: () => void
  onToggleMute: () => void
  onStop: () => void
  onClear: () => void
  className?: string
}

export const AIPromptBox: React.FC<AIPromptBoxProps> = ({
  messages,
  currentStreamingText,
  isStreaming,
  isLoading,
  isListening,
  isSpeaking,
  isMuted,
  isConnected,
  inputValue,
  onInputChange,
  onSend,
  onToggleMic,
  onToggleMute,
  onStop,
  onClear,
  className,
}) => {
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, currentStreamingText])

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      onSend()
    }
  }

  return (
    <div className={cn('flex flex-col h-full', className)}>
      {/* Messages */}
      <div className="flex-1 overflow-y-auto space-y-3 pr-1 scrollbar-thin scrollbar-thumb-white/10">
        {messages.length === 0 && !isStreaming && (
          <div className="flex flex-col items-center justify-center h-full text-center text-white/40 gap-3">
            <Mic className="w-10 h-10" />
            <p className="text-sm">Ask me anything — type or speak</p>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={cn(
              'rounded-xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap break-words max-w-[90%]',
              msg.role === 'user'
                ? 'ml-auto bg-purple-600/80 text-white'
                : 'bg-white/10 text-white/90'
            )}
          >
            {msg.content}
          </div>
        ))}

        {isStreaming && currentStreamingText && (
          <div className="bg-white/10 text-white/90 rounded-xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap break-words max-w-[90%]">
            {currentStreamingText}
            <span className="inline-block w-1.5 h-4 bg-purple-400 ml-1 animate-pulse align-middle" />
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Status bar */}
      <div className="flex items-center gap-3 py-2 text-xs text-white/40">
        {isListening && (
          <span className="flex items-center gap-1 text-red-400">
            <span className="w-1.5 h-1.5 rounded-full bg-red-400 animate-pulse" />
            Listening
          </span>
        )}
        {isSpeaking && (
          <span className="flex items-center gap-1 text-purple-400">
            <span className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-pulse" />
            Speaking
          </span>
        )}
        {isStreaming && (
          <span className="flex items-center gap-1 text-blue-400">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse" />
            Generating
          </span>
        )}
        <span className={cn('ml-auto', isConnected ? 'text-green-400' : 'text-red-400')}>
          {isConnected ? '● Connected' : '● Disconnected'}
        </span>
      </div>

      {/* Input row */}
      <div className="flex items-end gap-2 mt-1">
        <textarea
          value={inputValue}
          onChange={(e) => onInputChange(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={isConnected ? 'Type or speak your message…' : 'Backend not connected…'}
          disabled={!isConnected}
          rows={2}
          className="flex-1 resize-none rounded-xl bg-white/10 border border-white/10 text-white placeholder-white/30 text-sm px-4 py-3 focus:outline-none focus:border-purple-500 transition disabled:opacity-40"
        />

        {/* Action buttons */}
        <div className="flex flex-col gap-1.5">
          <button
            onClick={onSend}
            disabled={!inputValue.trim() || isLoading || !isConnected}
            className="p-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 disabled:bg-white/10 text-white transition"
            title="Send"
          >
            <Send className="w-4 h-4" />
          </button>
          <button
            onClick={onToggleMic}
            className={cn(
              'p-2.5 rounded-xl text-white transition',
              isListening ? 'bg-red-600 hover:bg-red-500' : 'bg-white/10 hover:bg-white/20'
            )}
            title={isListening ? 'Stop mic' : 'Start mic'}
          >
            {isListening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Bottom controls */}
      <div className="flex items-center gap-2 mt-2">
        <button
          onClick={onToggleMute}
          className={cn(
            'p-2 rounded-lg text-white/60 hover:text-white transition text-xs flex items-center gap-1',
            isMuted ? 'text-white/30' : ''
          )}
          title={isMuted ? 'Unmute' : 'Mute voice'}
        >
          {isMuted ? <VolumeX className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5" />}
          <span>{isMuted ? 'Muted' : 'Voice on'}</span>
        </button>

        {isStreaming && (
          <button
            onClick={onStop}
            className="p-2 rounded-lg text-orange-400 hover:text-orange-300 transition text-xs flex items-center gap-1"
          >
            <Square className="w-3.5 h-3.5" />
            <span>Stop</span>
          </button>
        )}

        <button
          onClick={onClear}
          className="ml-auto p-2 rounded-lg text-white/30 hover:text-white/60 transition text-xs flex items-center gap-1"
        >
          <Trash2 className="w-3.5 h-3.5" />
          <span>Clear</span>
        </button>
      </div>
    </div>
  )
}
