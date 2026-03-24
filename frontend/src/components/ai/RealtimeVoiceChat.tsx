import React, { useState, useRef, useEffect } from 'react'
import { Mic, MicOff, Send, Square, Bot, Sparkles, Volume2, VolumeX, Zap } from 'lucide-react'
import { useRealtimeVoice } from '../../hooks/useRealtimeVoice'
import { 
  ExpandableChat, 
  ChatBody, 
  ChatFooter, 
  MessageBubble 
} from '../ui/expandable-chat'

export const RealtimeVoiceChat: React.FC = () => {
  const {
    messages,
    isListening,
    isSpeaking,
    isConnected,
    partialTranscript,
    isAiResponding,
    startListening,
    stopListening,
    sendTextMessage,
    interruptAI
  } = useRealtimeVoice()

  const [inputValue, setInputValue] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, partialTranscript])

  const handleSend = () => {
    if (inputValue.trim()) {
      sendTextMessage(inputValue)
      setInputValue('')
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const toggleVoice = () => {
    if (isListening) {
      stopListening()
    } else {
      startListening()
    }
  }

  const handleInterrupt = () => {
    if (isAiResponding || isSpeaking) {
      interruptAI()
    }
  }

  return (
    <ExpandableChat isStreaming={isAiResponding}>
      <div className="flex flex-col h-full bg-gray-50 relative">
        
        {/* Connection Status */}
        {!isConnected && (
          <div className="bg-yellow-50 border-b border-yellow-200 p-3 text-center">
            <span className="text-yellow-800 text-sm flex items-center justify-center gap-2">
              <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse" />
              Connecting to Real-time AI Mentor...
            </span>
          </div>
        )}
        
        {/* Real-time Status Indicator */}
        {isConnected && (
          <div className="bg-green-50 border-b border-green-200 p-2 text-center">
            <span className="text-green-800 text-xs flex items-center justify-center gap-2">
              <Zap className="w-3 h-3" />
              Real-time Streaming Active
              {isAiResponding && <span className="animate-pulse">• AI Responding</span>}
            </span>
          </div>
        )}
        
        {/* Messages List */}
        <ChatBody>
          <div className="space-y-4 pb-4">
            {messages.length === 0 && isConnected && (
              <div className="flex flex-col items-center justify-center min-h-[300px] px-4 text-center space-y-4">
                <div className="p-4 rounded-2xl bg-gradient-to-r from-indigo-500 to-purple-600 shadow-lg text-white">
                  <Sparkles className="w-8 h-8" />
                </div>
                <div className="space-y-2">
                  <h4 className="font-semibold text-gray-800 text-lg">Real-time AI Ready!</h4>
                  <p className="text-gray-600 text-sm max-w-xs mx-auto leading-relaxed">
                    Start speaking for instant voice conversation, or type your question below.
                  </p>
                  <div className="text-xs text-gray-500 mt-2">
                    ⚡ Streaming • 🎤 Voice • 💬 Text • 🛑 Interrupt
                  </div>
                </div>
              </div>
            )}
            
            {messages.map((msg, i) => (
              <MessageBubble 
                key={i} 
                role={msg.role} 
                content={msg.content} 
                isStreaming={!msg.isComplete && msg.role === 'assistant'} 
              />
            ))}
            
            {/* Live Partial Transcript */}
            {partialTranscript && (
              <div className="flex justify-end mb-4">
                <div className="max-w-[80%] rounded-2xl px-4 py-3 bg-blue-50 text-blue-800 border border-blue-200">
                  <div className="text-sm flex items-center gap-2">
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                    <span className="opacity-70">{partialTranscript}</span>
                  </div>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        </ChatBody>

        {/* Input Area */}
        <ChatFooter>
          <div className="space-y-3">
            
            {/* Voice Controls */}
            <div className="flex items-center justify-center space-x-4">
              
              {/* Microphone Button */}
              <button
                onClick={toggleVoice}
                disabled={!isConnected}
                className={`
                  p-3 rounded-full transition-all duration-200 shadow-lg relative
                  ${isListening 
                    ? 'bg-red-500 hover:bg-red-600 text-white' 
                    : 'bg-indigo-600 hover:bg-indigo-700 text-white hover:scale-105'
                  }
                  ${!isConnected ? 'opacity-50 cursor-not-allowed' : ''}
                `}
              >
                {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                {isListening && (
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-400 rounded-full animate-ping" />
                )}
              </button>

              {/* AI Speaking Indicator */}
              {isSpeaking && (
                <div className="flex items-center space-x-2 text-green-600">
                  <Volume2 className="w-5 h-5" />
                  <div className="flex space-x-1">
                    <div className="w-1 h-4 bg-green-500 rounded animate-pulse" />
                    <div className="w-1 h-6 bg-green-500 rounded animate-pulse" style={{ animationDelay: '0.1s' }} />
                    <div className="w-1 h-4 bg-green-500 rounded animate-pulse" style={{ animationDelay: '0.2s' }} />
                  </div>
                  <span className="text-sm font-medium">AI Speaking</span>
                </div>
              )}

              {/* AI Responding Indicator */}
              {isAiResponding && !isSpeaking && (
                <div className="flex items-center space-x-2 text-blue-600">
                  <Zap className="w-5 h-5" />
                  <span className="text-sm font-medium">AI Thinking...</span>
                </div>
              )}

              {/* Interrupt Button */}
              {(isAiResponding || isSpeaking) && (
                <button
                  onClick={handleInterrupt}
                  className="p-2 rounded-lg bg-orange-500 hover:bg-orange-600 text-white transition-colors shadow-lg"
                  title="Interrupt AI"
                >
                  <Square className="w-4 h-4" />
                </button>
              )}
            </div>

            {/* Text Input */}
            <div className="flex items-center space-x-2">
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message or use voice..."
                disabled={!isConnected}
                className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent disabled:opacity-50"
              />
              <button
                onClick={handleSend}
                disabled={!inputValue.trim() || !isConnected}
                className="p-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>

            {/* Status Indicators */}
            <div className="flex items-center justify-between text-xs text-gray-500">
              <div className="flex items-center space-x-4">
                <span className={`flex items-center space-x-1 ${isConnected ? 'text-green-600' : 'text-red-600'}`}>
                  <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
                  <span>{isConnected ? 'Real-time Connected' : 'Disconnected'}</span>
                </span>
                
                {isListening && (
                  <span className="text-blue-600 flex items-center space-x-1">
                    <div className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
                    <span>Listening Live</span>
                  </span>
                )}
              </div>
              
              <span className="text-gray-400">
                Real-time streaming • Press Enter to send
              </span>
            </div>
          </div>
        </ChatFooter>
      </div>
    </ExpandableChat>
  )
}