import React, { useEffect, useRef } from 'react'
import { Mic, MicOff, Send, Square, Volume2, VolumeX, Trash2, Copy } from 'lucide-react'
import { useSpeechToText } from '../../hooks/useSpeechToText'
import { useTextToSpeech } from '../../hooks/useTextToSpeech'
import { useAIChat } from '../../hooks/useAIChat'

export const AIAssistantMain: React.FC = () => {
  const { transcript, isListening, startListening, stopListening, resetTranscript } = useSpeechToText()
  const { isSpeaking, isMuted, speak, stop, toggleMute } = useTextToSpeech()
  const { messages, isLoading, isStreaming, error, sendMessage, stopGeneration, clearMessages, currentStreamingText } = useAIChat()

  const [inputValue, setInputValue] = React.useState('')
  const [isConnected, setIsConnected] = React.useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const lastSpokenRef = useRef('')

  // Check WebSocket connection status
  React.useEffect(() => {
    const checkConnection = async () => {
      try {
        const response = await fetch('http://localhost:8001/health')
        setIsConnected(response.ok)
      } catch (err) {
        setIsConnected(false)
      }
    }

    checkConnection()
    const interval = setInterval(checkConnection, 3000)
    return () => clearInterval(interval)
  }, [])

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Update input with speech transcript
  useEffect(() => {
    setInputValue(transcript)
  }, [transcript])

  // Speak new assistant messages as they stream
  useEffect(() => {
    if (isStreaming && currentStreamingText && currentStreamingText !== lastSpokenRef.current) {
      const newText = currentStreamingText.slice(lastSpokenRef.current.length)
      if (newText.trim()) {
        speak(newText)
        lastSpokenRef.current = currentStreamingText
      }
    }
  }, [currentStreamingText, isStreaming, speak])

  const handleSend = async () => {
    if (!inputValue.trim()) return

    await sendMessage(inputValue)
    setInputValue('')
    resetTranscript()
    lastSpokenRef.current = ''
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

  const handleCopyMessage = (content: string) => {
    navigator.clipboard.writeText(content)
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-6 shadow-lg">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">AI Voice Assistant</h1>
            <p className="text-blue-100">Real-time voice and text interaction with streaming responses</p>
          </div>
          <div className={`px-4 py-2 rounded-lg font-semibold ${isConnected ? 'bg-green-500 text-white' : 'bg-red-500 text-white'}`}>
            {isConnected ? '✅ Connected' : '❌ Disconnected'}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 overflow-hidden flex">
        {/* Chat Messages */}
        <div className="flex-1 flex flex-col bg-slate-800">
          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-6 space-y-4">
            {messages.length === 0 ? (
              <div className="flex items-center justify-center h-full">
                <div className="text-center">
                  <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full flex items-center justify-center mx-auto mb-4">
                    <Mic className="w-8 h-8 text-white" />
                  </div>
                  <h2 className="text-2xl font-bold text-white mb-2">Start Chatting</h2>
                  <p className="text-slate-400 max-w-md">
                    Click the microphone to speak, or type your message. The AI will respond with streaming text and voice.
                  </p>
                </div>
              </div>
            ) : (
              messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-2xl rounded-lg p-4 ${
                      msg.role === 'user'
                        ? 'bg-blue-600 text-white'
                        : 'bg-slate-700 text-slate-100 border border-slate-600'
                    }`}
                  >
                    <p className="text-sm leading-relaxed whitespace-pre-wrap break-words">{msg.content}</p>
                    {msg.role === 'assistant' && (
                      <div className="flex items-center gap-2 mt-2 pt-2 border-t border-slate-600">
                        <button
                          onClick={() => handleCopyMessage(msg.content)}
                          className="text-xs text-slate-400 hover:text-slate-200 flex items-center gap-1"
                        >
                          <Copy className="w-3 h-3" />
                          Copy
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}

            {isStreaming && currentStreamingText && (
              <div className="flex justify-start">
                <div className="max-w-2xl rounded-lg p-4 bg-slate-700 text-slate-100 border border-slate-600">
                  <p className="text-sm leading-relaxed whitespace-pre-wrap break-words">{currentStreamingText}</p>
                  <div className="flex space-x-1 mt-2">
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Error Display */}
          {error && (
            <div className="bg-red-900 border border-red-700 text-red-100 px-6 py-3 mx-6 rounded-lg mb-4">
              {error}
            </div>
          )}

          {!isConnected && (
            <div className="bg-yellow-900 border border-yellow-700 text-yellow-100 px-6 py-4 mx-6 rounded-lg mb-4">
              <p className="font-semibold mb-2">⚠️ Backend Not Connected</p>
              <p className="text-sm">The AI service is not running. Please start the backend:</p>
              <code className="block bg-black bg-opacity-30 p-2 rounded mt-2 text-xs">python backend/main_minimal.py</code>
            </div>
          )}

          {/* Input Area */}
          <div className="bg-slate-700 border-t border-slate-600 p-6">
            <div className="max-w-6xl mx-auto space-y-4">
              {/* Voice Controls */}
              <div className="flex items-center gap-4">
                {/* Microphone Button */}
                <button
                  onClick={toggleMicrophone}
                  className={`p-3 rounded-full transition-all ${
                    isListening
                      ? 'bg-red-600 hover:bg-red-700 text-white'
                      : 'bg-blue-600 hover:bg-blue-700 text-white'
                  }`}
                  title={isListening ? 'Stop listening' : 'Start listening'}
                >
                  {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
                </button>

                {/* Mute Button */}
                <button
                  onClick={toggleMute}
                  className={`p-3 rounded-full transition-all ${
                    isMuted
                      ? 'bg-gray-600 hover:bg-gray-700 text-white'
                      : 'bg-purple-600 hover:bg-purple-700 text-white'
                  }`}
                  title={isMuted ? 'Unmute voice' : 'Mute voice'}
                >
                  {isMuted ? <VolumeX className="w-5 h-5" /> : <Volume2 className="w-5 h-5" />}
                </button>

                {/* Stop Generation Button */}
                {isStreaming && (
                  <button
                    onClick={stopGeneration}
                    className="p-3 rounded-full bg-orange-600 hover:bg-orange-700 text-white transition-all"
                    title="Stop generation"
                  >
                    <Square className="w-5 h-5" />
                  </button>
                )}

                {/* Clear Button */}
                <button
                  onClick={clearMessages}
                  className="p-3 rounded-full bg-gray-600 hover:bg-gray-700 text-white transition-all"
                  title="Clear messages"
                >
                  <Trash2 className="w-5 h-5" />
                </button>

                {/* Status Indicators */}
                <div className="flex-1 flex items-center gap-4 text-sm text-slate-300">
                  {isListening && (
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                      <span>Listening...</span>
                    </div>
                  )}
                  {isSpeaking && (
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 bg-purple-500 rounded-full animate-pulse" />
                      <span>Speaking...</span>
                    </div>
                  )}
                  {isStreaming && (
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
                      <span>Generating...</span>
                    </div>
                  )}
                </div>
              </div>

              {/* Text Input */}
              <div className="flex gap-3">
                <textarea
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder={!isConnected ? "Backend not connected..." : "Type your message or speak using the microphone..."}
                  disabled={!isConnected}
                  className="flex-1 bg-slate-600 text-white placeholder-slate-400 rounded-lg p-3 border border-slate-500 focus:border-blue-500 focus:outline-none resize-none disabled:opacity-50 disabled:cursor-not-allowed"
                  rows={3}
                />
                <button
                  onClick={handleSend}
                  disabled={!inputValue.trim() || isLoading || !isConnected}
                  className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white rounded-lg p-3 transition-all"
                  title={!isConnected ? "Backend not connected" : "Send message"}
                >
                  <Send className="w-5 h-5" />
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
