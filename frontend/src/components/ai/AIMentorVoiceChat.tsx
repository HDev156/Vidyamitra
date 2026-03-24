import React, { useState, useRef, useEffect } from 'react'
import { Mic, MicOff, Send, Square, Bot, Sparkles, Volume2, VolumeX } from 'lucide-react'
import { useVoiceStream } from '../../hooks/useVoiceStream'
import { 
  ExpandableChat, 
  ChatBody, 
  ChatFooter, 
  MessageBubble 
} from '../ui/expandable-chat'

export const AIMentorVoiceChat: React.FC = () => {
  const {
    messages,
    isListening,
    isSpeaking,
    isStreaming,
    isConnected,
    interimText,
    startListening,
    stopListening,
    sendMessage,
    interrupt
  } = useVoiceStream()

  const [inputValue, setInputValue] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, interimText])

  const handleSend = () => {
    if (inputValue.trim()) {
      sendMessage(inputValue)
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
    if (isStreaming || isSpeaking) {
      interrupt()
    }
  }

  return (
    <ExpandableChat isStreaming={isStreaming}>
      <div className="flex flex-col h-full bg-gray-50 relative">
        
        {/* Connection Status */}
        {!isConnected && (
          <div className="bg-yellow-50 border-b border-yellow-200 p-3 text-center">
            <span className="text-yellow-800 text-sm">Connecting to AI Mentor...</span>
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
                  <h4 className="font-semibold text-gray-800 text-lg">Ready to Chat!</h4>
                  <p className="text-gray-600 text-sm max-w-xs mx-auto leading-relaxed">
                    Start speaking or type your question about careers, skills, or interviews.
                  </p>
                </div>
              </div>
            )}
            
            {messages.map((msg, i) => (
              <MessageBubble 
                key={i} 
                role={msg.role} 
                content={msg.content} 
                isStreaming={isStreaming && i === messages.length - 1 && msg.role === 'assistant'} 
              />
            ))}
            
            {/* Interim Text Display */}
            {interimText && (
              <div className="flex justify-end mb-4">
                <div className="max-w-[80%] rounded-2xl px-4 py-3 bg-indigo-100 text-indigo-800 border border-indigo-200">
                  <div className="text-sm opacity-70">{interimText}</div>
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
                  p-3 rounded-full transition-all duration-200 shadow-lg
                  ${isListening 
                    ? 'bg-red-500 hover:bg-red-600 text-white animate-pulse' 
                    : 'bg-indigo-600 hover:bg-indigo-700 text-white hover:scale-105'
                  }
                  ${!isConnected ? 'opacity-50 cursor-not-allowed' : ''}
                `}
              >
                {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
              </button>

              {/* Speaking Indicator */}
              {isSpeaking && (
                <div className="flex items-center space-x-2 text-green-600">
                  <Volume2 className="w-5 h-5" />
                  <span className="text-sm font-medium">AI Speaking...</span>
                </div>
              )}

              {/* Interrupt Button */}
              {(isStreaming || isSpeaking) && (
                <button
                  onClick={handleInterrupt}
                  className="p-2 rounded-lg bg-orange-500 hover:bg-orange-600 text-white transition-colors"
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
                placeholder="Type your message..."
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
                  <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
                </span>
                
                {isListening && (
                  <span className="text-blue-600 flex items-center space-x-1">
                    <div className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
                    <span>Listening</span>
                  </span>
                )}
              </div>
              
              <span className="text-gray-400">
                Press Enter to send • Hold mic to speak
              </span>
            </div>
          </div>
        </ChatFooter>
      </div>
    </ExpandableChat>
  )
}