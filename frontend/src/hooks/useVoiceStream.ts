import { useState, useEffect, useRef, useCallback } from 'react'
import { MentorWebSocket, Message, WebSocketMessage } from '../lib/websocket'
import { StreamingAudioPlayer } from '../lib/audioPlayer'
import { processMessageText } from '../lib/textCleaner'

export const useVoiceStream = () => {
  const [messages, setMessages] = useState<Message[]>([])
  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [isStreaming, setIsStreaming] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const [interimText, setInterimText] = useState('')
  
  const wsRef = useRef<MentorWebSocket | null>(null)
  const audioPlayerRef = useRef<StreamingAudioPlayer | null>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const currentAssistantMessageRef = useRef<string>('')

  // Initialize WebSocket and audio player
  useEffect(() => {
    const handleMessage = (message: WebSocketMessage) => {
      switch (message.type) {
        case 'transcript_partial':
          setInterimText(message.data)
          break
          
        case 'transcript_final':
          setInterimText('')
          if (message.data.trim()) {
            addUserMessage(message.data)
          }
          break
          
        case 'ai_text_chunk':
          setIsStreaming(true)
          const processedText = processMessageText(message.data)
          
          // Update current assistant message
          currentAssistantMessageRef.current += processedText
          
          setMessages(prev => {
            const lastMessage = prev[prev.length - 1]
            if (lastMessage && lastMessage.role === 'assistant') {
              return [
                ...prev.slice(0, -1),
                { ...lastMessage, content: currentAssistantMessageRef.current }
              ]
            } else {
              currentAssistantMessageRef.current = processedText
              return [
                ...prev,
                { role: 'assistant', content: processedText, timestamp: Date.now() }
              ]
            }
          })
          break
          
        case 'ai_audio_chunk':
          audioPlayerRef.current?.playAudioChunk(message.data)
          break
          
        case 'interrupt':
          setIsStreaming(false)
          audioPlayerRef.current?.stop()
          currentAssistantMessageRef.current = ''
          break
          
        case 'ready':
          console.log('AI Mentor ready')
          break
          
        case 'error':
          console.error('WebSocket error:', message.data)
          break
      }
    }

    const handleConnectionChange = (connected: boolean) => {
      setIsConnected(connected)
    }

    // Initialize services
    wsRef.current = new MentorWebSocket(handleMessage, handleConnectionChange)
    audioPlayerRef.current = new StreamingAudioPlayer(setIsSpeaking)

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
      { role: 'user', content: text, timestamp: Date.now() }
    ])
    currentAssistantMessageRef.current = ''
  }, [])

  const startListening = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        } 
      })
      
      streamRef.current = stream
      
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      })
      
      mediaRecorderRef.current = mediaRecorder
      
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          // Convert to base64 and send
          const reader = new FileReader()
          reader.onload = () => {
            const base64 = (reader.result as string).split(',')[1]
            wsRef.current?.sendAudioChunk(base64)
          }
          reader.readAsDataURL(event.data)
        }
      }
      
      mediaRecorder.start(100) // Send chunks every 100ms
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

  const sendMessage = useCallback((text: string) => {
    if (text.trim()) {
      addUserMessage(text)
      wsRef.current?.sendTextMessage(text)
      currentAssistantMessageRef.current = ''
    }
  }, [addUserMessage])

  const interrupt = useCallback(() => {
    wsRef.current?.sendInterrupt()
    setIsStreaming(false)
    audioPlayerRef.current?.stop()
    currentAssistantMessageRef.current = ''
  }, [])

  return {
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
  }
}