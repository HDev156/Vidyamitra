import { useState, useEffect, useRef, useCallback } from 'react'
import { RealtimeWebSocket, RealtimeMessage, WebSocketEvent } from '../lib/realtimeWebSocket'
import { RealtimeAudioManager } from '../lib/realtimeAudio'

export const useRealtimeVoice = () => {
  const [messages, setMessages] = useState<RealtimeMessage[]>([])
  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const [partialTranscript, setPartialTranscript] = useState('')
  const [isAiResponding, setIsAiResponding] = useState(false)
  
  const wsRef = useRef<RealtimeWebSocket | null>(null)
  const audioManagerRef = useRef<RealtimeAudioManager | null>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const currentAssistantMessageRef = useRef<string>('')

  // Initialize WebSocket and audio manager
  useEffect(() => {
    const handleWebSocketEvent = (event: WebSocketEvent) => {
      switch (event.type) {
        case 'transcript_partial':
          // Show live transcription
          setPartialTranscript(event.data)
          break
          
        case 'transcript_final':
          // Clear partial and add user message
          setPartialTranscript('')
          if (event.data.trim()) {
            addUserMessage(event.data)
          }
          break
          
        case 'ai_text_chunk':
          // Stream AI text word by word
          setIsAiResponding(true)
          currentAssistantMessageRef.current += event.data
          
          setMessages(prev => {
            const lastMessage = prev[prev.length - 1]
            if (lastMessage && lastMessage.role === 'assistant' && !lastMessage.isComplete) {
              return [
                ...prev.slice(0, -1),
                { 
                  ...lastMessage, 
                  content: currentAssistantMessageRef.current,
                  timestamp: Date.now()
                }
              ]
            } else {
              currentAssistantMessageRef.current = event.data
              return [
                ...prev,
                { 
                  role: 'assistant', 
                  content: event.data, 
                  timestamp: Date.now(),
                  isComplete: false
                }
              ]
            }
          })
          break
          
        case 'ai_audio_chunk':
          // Play audio immediately
          audioManagerRef.current?.playAudioChunk(event.data)
          break
          
        case 'interrupt':
          // Stop everything immediately
          setIsAiResponding(false)
          audioManagerRef.current?.stopImmediately()
          
          // Mark last message as complete
          setMessages(prev => {
            if (prev.length > 0 && prev[prev.length - 1].role === 'assistant') {
              return [
                ...prev.slice(0, -1),
                { ...prev[prev.length - 1], isComplete: true }
              ]
            }
            return prev
          })
          
          currentAssistantMessageRef.current = ''
          break
          
        case 'ready':
          console.log('AI Mentor ready for real-time conversation')
          break
          
        case 'error':
          console.error('WebSocket error:', event.data)
          setIsAiResponding(false)
          break
      }
    }

    const handleConnectionChange = (connected: boolean) => {
      setIsConnected(connected)
    }

    // Initialize services
    wsRef.current = new RealtimeWebSocket(handleWebSocketEvent, handleConnectionChange)
    audioManagerRef.current = new RealtimeAudioManager(setIsSpeaking)

    // Connect WebSocket
    wsRef.current.connect().catch(console.error)

    return () => {
      wsRef.current?.disconnect()
      stopListening()
    }
  }, [])

  const addUserMessage = useCallback((text: string) => {
    setMessages(prev => [
      ...prev,
      { role: 'user', content: text, timestamp: Date.now(), isComplete: true }
    ])
    currentAssistantMessageRef.current = ''
  }, [])

  const startListening = useCallback(async () => {
    try {
      // Get microphone access
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        } 
      })
      
      streamRef.current = stream
      
      // Create MediaRecorder for streaming
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      })
      
      mediaRecorderRef.current = mediaRecorder
      
      // Handle audio data
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0 && wsRef.current?.isConnected()) {
          // Convert to base64 and stream to backend
          const reader = new FileReader()
          reader.onload = () => {
            const base64 = (reader.result as string).split(',')[1]
            wsRef.current?.sendAudioChunk(base64)
          }
          reader.readAsDataURL(event.data)
        }
      }
      
      // Start recording with small chunks for real-time streaming
      mediaRecorder.start(100) // 100ms chunks
      setIsListening(true)
      wsRef.current?.startListening()
      
    } catch (error) {
      console.error('Error starting microphone:', error)
    }
  }, [])

  const stopListening = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop()
    }
    
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop())
      streamRef.current = null
    }
    
    setIsListening(false)
    wsRef.current?.stopListening()
  }, [])

  const sendTextMessage = useCallback((text: string) => {
    if (text.trim()) {
      addUserMessage(text)
      wsRef.current?.sendTextMessage(text)
      currentAssistantMessageRef.current = ''
    }
  }, [addUserMessage])

  const interruptAI = useCallback(() => {
    wsRef.current?.sendInterrupt()
    setIsAiResponding(false)
    audioManagerRef.current?.stopImmediately()
    
    // Mark current message as complete
    setMessages(prev => {
      if (prev.length > 0 && prev[prev.length - 1].role === 'assistant') {
        return [
          ...prev.slice(0, -1),
          { ...prev[prev.length - 1], isComplete: true }
        ]
      }
      return prev
    })
    
    currentAssistantMessageRef.current = ''
  }, [])

  return {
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
  }
}