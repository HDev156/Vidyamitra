import React, { useRef, useEffect } from 'react'
import { Mic, MicOff, Send, Square, Bot, Sparkles, Volume2, Zap, AlertCircle } from 'lucide-react'
import { useRealStreamingVoice } from '../../hooks/useRealStreamingVoice'
import { 
  ExpandableChat, 
  ChatBody, 
  ChatFooter, 
  MessageBubble 
} from '../ui/expandable-chat'

export const RealStreamingVoiceChat: React.FC = () => {
  const {
    messages,
    isListening,
    isConnected,
    isAiResponding,
    inputValue,
    startListening,
    stopListening,
    sendRealTextMessage,
    interruptRealAI,
    handleInputChange
  } = useRealStreamingVoice()

  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = () => {
    if (inputValue.trim()) {
      sendRealTextMessage(inputValue)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const toggleMicrophone = () => {
    if (isListening) {
      stopListening()
    } else {
      startListening()
    }
  }

  const handleInterrupt = () => {
    if (isAiResponding) {
      interruptRealAI()
    }
  }

  return (
    <ExpandableChat isStreaming={isAiResponding}>
      <div className="flex flex-col h-full bg-gray-50 relative">
        
        {/* Real Connection Status */}
        {!isConnected && (
          <div className="bg-red-50 border-b border-red-200 p-3 text-center">
            <span className="text-red-800 text-sm flex items-center justify-center gap-2">
              <AlertCircle className="w-4 h-4" />
              Connecting to Real Streaming AI...
            </span>
          </div>
        )}
        
        {/* Real-time Status Indicator */}
        {isConnected && (
          <div className="bg-green-50 border-b border-green-200 p-2 text-center">
            <span className="text-green-800 text-xs flex items-center justify-center gap-2">
              <Zap className="w-3 h-3" />
              REAL Streaming Active - Gemini 2.5 Flash + Browser Voice
              {isAiResponding && <span className="animate-pulse">• AI Speaking</span>}
            </span>
          </div>
        )}
        
        {/* Messages List */}
        <ChatBody>
          <div className="space-y-4 pb-4">
            {messages.length === 0 && isConnected && (
              <div className="flex flex-col items-center justify-center min-h-[300px] px-4 text-center space-y-4">
                <div className="p-4 rounded-2xl bg-gradient-to-r from-green-500 to-blue-600 shadow-lg text-white">
                  <Sparkles className="w-8 h-8" />
                </div>
                <div className="space-y-2">
                  <h4 className="font-semibold text-gray-800 text-lg">REAL AI Streaming Ready!</h4>
                  <p className="text-gray-600 text-sm max-w-xs mx-auto leading-relaxed">
                    Click the microphone to speak, or type your question. AI responds with real Gemini streaming + browser voice.
                  </p>
                  <div className="text-xs text-gray-500 mt-2 space-y-1">
                    <div>🎤 Browser Speech Recognition</div>
                    <div>🧠 Real Gemini 2.5 Flash</div>
                    <div>🔊 Browser Text-to-Speech</div>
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
            
            <div ref={messagesEndRef} />
          </div>
        </ChatBody>

        {/* Text Input Area */}
        <ChatFooter>
          <div className="space-y-3">
            
            {/* Voice Controls */}
            <div className="flex items-center justify-center space-x-4">
              
              {/* Microphone Button */}
              <button
                onClick={toggleMicrophone}
                disabled={!isConnected}
                className={`
                  p-3 rounded-full transition-all duration-200 shadow-lg relative
                  ${isListening 
                    ? 'bg-red-500 hover:bg-red-600 text-white animate-pulse' 
                    : 'bg-green-600 hover:bg-green-700 text-white hover:scale-105'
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
              {isAiResponding && (
                <div className="flex items-center space-x-2 text-blue-600">
                  <Volume2 className="w-5 h-5" />
                  <div className="flex space-x-1">
                    <div className="w-1 h-4 bg-blue-500 rounded animate-pulse" />
                    <div className="w-1 h-6 bg-blue-500 rounded animate-pulse" style={{ animationDelay: '0.1s' }} />
                    <div className="w-1 h-4 bg-blue-500 rounded animate-pulse" style={{ animationDelay: '0.2s' }} />
                  </div>
                  <span className="text-sm font-medium">AI Speaking</span>
                </div>
              )}

              {/* Interrupt Button */}
              {isAiResponding && (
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
              <div className="flex-1 relative">
                <input
                  type="text"
                  value={inputValue}
                  onChange={(e) => handleInputChange(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder={isListening ? "Listening... speak now (auto-send on silence)" : "Type or speak..."}
                  disabled={!isConnected}
                  className={`
                    w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:border-transparent disabled:opacity-50
                    ${isListening 
                      ? 'border-green-300 focus:ring-green-500 bg-green-50' 
                      : 'border-gray-300 focus:ring-indigo-500'
                    }
                  `}
                />
                {isListening && (
                  <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                  </div>
                )}
              </div>
              {!isListening && (
                <button
                  onClick={handleSend}
                  disabled={!inputValue.trim() || !isConnected}
                  className="p-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Send className="w-4 h-4" />
                </button>
              )}
            </div>

            {/* Status Indicators */}
            <div className="flex items-center justify-between text-xs text-gray-500">
              <div className="flex items-center space-x-4">
                <span className={`flex items-center space-x-1 ${isConnected ? 'text-green-600' : 'text-red-600'}`}>
                  <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
                  <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
                </span>
                
                {isListening && (
                  <span className="text-green-600 flex items-center space-x-1">
                    <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                    <span>Listening (auto-send on silence)</span>
                  </span>
                )}
              </div>
              
              <span className="text-gray-400">
                Real streaming • Auto-send • Browser voice
              </span>
            </div>
          </div>
        </ChatFooter>
      </div>
    </ExpandableChat>
  )
}