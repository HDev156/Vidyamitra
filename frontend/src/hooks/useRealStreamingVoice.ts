import { useState, useEffect, useRef, useCallback } from 'react'
import { RealStreamingWebSocket, StreamingMessage, WebSocketEvent } from '../lib/realWebSocket'
import { RealAudioQueue } from '../lib/realAudioQueue'

export const useRealStreamingVoice = () => {
  const [messages, setMessages] = useState<StreamingMessage[]>([])
  const [isListening, setIsListening] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const [isAiResponding, setIsAiResponding] = useState(false)
  const [inputValue, setInputValue] = useState('')
  
  const wsRef = useRef<RealStreamingWebSocket | null>(null)
  const recognitionRef = useRef<any>(null)
  const currentAssistantMessageRef = useRef<string>('')
  const silenceTimeoutRef = useRef<NodeJS.Timeout | null>(null)
  const lastTranscriptRef = useRef<string>('')

  // Initialize Speech Recognition
  useEffect(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition
    if (SpeechRecognition) {
      recognitionRef.current = new SpeechRecognition()
      recognitionRef.current.continuous = true
      recognitionRef.current.interimResults = true
      recognitionRef.current.lang = 'en-US'

      recognitionRef.current.onstart = () => {
        console.log('Speech recognition started')
      }

      recognitionRef.current.onresult = (event: any) => {
        let transcript = ''
        let isFinal = false
        
        for (let i = event.resultIndex; i < event.results.length; i++) {
          transcript += event.results[i][0].transcript
          if (event.results[i].isFinal) {
            isFinal = true
          }
        }
        
        // Update input field with live transcript
        setInputValue(transcript)
        lastTranscriptRef.current = transcript

        // Clear existing silence timeout
        if (silenceTimeoutRef.current) {
          clearTimeout(silenceTimeoutRef.current)
        }

        // If final result, set timeout to auto-send after silence
        if (isFinal && transcript.trim()) {
          silenceTimeoutRef.current = setTimeout(() => {
            // Auto-send when user stops speaking (silence detected)
            if (transcript.trim()) {
              console.log('Auto-sending after silence:', transcript)
              // Send the message
              setMessages(prev => [
                ...prev,
                { role: 'user', content: transcript, timestamp: Date.now(), isComplete: true }
              ])
              wsRef.current?.sendRealTextMessage(transcript)
              setInputValue('')
              lastTranscriptRef.current = ''
            }
          }, 1500) // 1.5 second silence threshold
        }
      }

      recognitionRef.current.onerror = (event: any) => {
        console.error('Speech recognition error:', event.error)
      }

      recognitionRef.current.onend = () => {
        console.log('Speech recognition ended')
        setIsListening(false)
        
        // If there's pending text, send it
        if (lastTranscriptRef.current.trim()) {
          const finalText = lastTranscriptRef.current
          setMessages(prev => [
            ...prev,
            { role: 'user', content: finalText, timestamp: Date.now(), isComplete: true }
          ])
          wsRef.current?.sendRealTextMessage(finalText)
          setInputValue('')
          lastTranscriptRef.current = ''
        }
      }
    }
  }, [])

  // Define speakText before WebSocket useEffect
  const speakText = useCallback((text: string) => {
    if (!text.trim()) return
    
    // Clean text for speech only (don't modify display text)
    let cleanText = text
      .replace(/\*\*/g, '') // Remove bold markers
      .replace(/\*/g, '') // Remove italic markers
      .replace(/`/g, '') // Remove code markers
      .replace(/#{1,6}\s*/g, '') // Remove headers
      .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '$1') // Convert links to text
      .replace(/https?:\/\/[^\s]+/g, '') // Remove URLs
      .replace(/\n+/g, ' ') // Replace newlines with spaces
      .replace(/\s+/g, ' ') // Normalize spaces
      .trim()
    
    if (!cleanText) return
    
    // Queue speech instead of canceling (reduces latency)
    const utterance = new SpeechSynthesisUtterance(cleanText)
    
    // Ultra-low latency voice settings - more human-like
    utterance.rate = 0.9 // Slightly faster for natural flow
    utterance.pitch = 1.0 // Natural pitch
    utterance.volume = 1.0
    
    // Select the BEST available voice from top tier
    const voices = window.speechSynthesis.getVoices()
    if (voices.length > 0) {
      // Top tier voices in priority order
      const topTierVoices = [
        'Google US English',
        'Google UK English',
        'Samantha',
        'Victoria',
        'Zira',
        'Aria',
        'Natasha',
        'Ava',
        'Siri',
        'Alexa'
      ]
      
      // Find the first available top tier voice
      let selectedVoice = null
      for (const voiceName of topTierVoices) {
        selectedVoice = voices.find(v => v.name.includes(voiceName))
        if (selectedVoice) break
      }
      
      // Fallback to any English voice if no top tier found
      if (!selectedVoice) {
        selectedVoice = voices.find(v => v.lang.startsWith('en')) || voices[0]
      }
      
      if (selectedVoice) {
        utterance.voice = selectedVoice
      }
    }
    
    window.speechSynthesis.speak(utterance)
  }, [])

  // Initialize real WebSocket
  useEffect(() => {
    const handleRealWebSocketEvent = (event: WebSocketEvent) => {
      switch (event.type) {
        case 'ai_text_chunk':
          // Stream real AI text word by word
          setIsAiResponding(true)
          currentAssistantMessageRef.current += event.data
          
          // Speak the chunk immediately (non-blocking)
          speakText(event.data)
          
          // Update messages with ORIGINAL text (not cleaned)
          setMessages(prev => {
            const lastMessage = prev[prev.length - 1]
            if (lastMessage && lastMessage.role === 'assistant' && !lastMessage.isComplete) {
              return [
                ...prev.slice(0, -1),
                { 
                  ...lastMessage, 
                  content: currentAssistantMessageRef.current,
                  timestamp: Date.now(),
                  isComplete: false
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
          
        case 'ai_response_complete':
          // Mark response as complete
          setIsAiResponding(false)
          setMessages(prev => {
            if (prev.length > 0 && prev[prev.length - 1].role === 'assistant' && !prev[prev.length - 1].isComplete) {
              return [
                ...prev.slice(0, -1),
                { ...prev[prev.length - 1], isComplete: true }
              ]
            }
            return prev
          })
          currentAssistantMessageRef.current = ''
          break
          
        case 'interrupt':
          // Stop AI response
          setIsAiResponding(false)
          window.speechSynthesis.cancel()
          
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
          console.log('Real streaming AI Mentor ready')
          break
          
        case 'error':
          console.error('Real WebSocket error:', event.data)
          setIsAiResponding(false)
          
          // Mark last message as complete if it's an assistant message
          setMessages(prev => {
            if (prev.length > 0 && prev[prev.length - 1].role === 'assistant' && !prev[prev.length - 1].isComplete) {
              return [
                ...prev.slice(0, -1),
                { ...prev[prev.length - 1], isComplete: true }
              ]
            }
            return prev
          })
          break
      }
    }

    const handleRealConnectionChange = (connected: boolean) => {
      setIsConnected(connected)
    }

    // Initialize real WebSocket
    wsRef.current = new RealStreamingWebSocket(handleRealWebSocketEvent, handleRealConnectionChange)

    // Connect real WebSocket
    wsRef.current.connect().catch(console.error)

    return () => {
      wsRef.current?.disconnect()
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
      if (silenceTimeoutRef.current) {
        clearTimeout(silenceTimeoutRef.current)
      }
      window.speechSynthesis.cancel()
    }
  }, [])

  const startListening = useCallback(() => {
    if (recognitionRef.current) {
      setInputValue('')
      lastTranscriptRef.current = ''
      recognitionRef.current.start()
      setIsListening(true)
    }
  }, [])

  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      recognitionRef.current.stop()
      setIsListening(false)
    }
    if (silenceTimeoutRef.current) {
      clearTimeout(silenceTimeoutRef.current)
    }
  }, [])

  const sendRealTextMessage = useCallback((text: string) => {
    if (text.trim()) {
      setMessages(prev => [
        ...prev,
        { role: 'user', content: text, timestamp: Date.now(), isComplete: true }
      ])
      wsRef.current?.sendRealTextMessage(text)
      currentAssistantMessageRef.current = ''
      setInputValue('')
    }
  }, [])

  const interruptRealAI = useCallback(() => {
    wsRef.current?.sendRealInterrupt()
    setIsAiResponding(false)
    window.speechSynthesis.cancel()
    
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

  // Handle manual input changes
  const handleInputChange = useCallback((value: string) => {
    setInputValue(value)
  }, [])

  return {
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
  }
}