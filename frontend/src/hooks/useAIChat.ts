import { useState, useRef, useCallback, useEffect } from 'react'

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: number
  isComplete: boolean
}

interface UseAIChatReturn {
  messages: Message[]
  isLoading: boolean
  isStreaming: boolean
  error: string | null
  sendMessage: (text: string) => Promise<void>
  stopGeneration: () => void
  clearMessages: () => void
  currentStreamingText: string
}

export const useAIChat = (): UseAIChatReturn => {
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [isStreaming, setIsStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [currentStreamingText, setCurrentStreamingText] = useState('')

  const abortControllerRef = useRef<AbortController | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const messageIdRef = useRef(0)

  // Initialize WebSocket connection
  useEffect(() => {
    let reconnectTimeout: NodeJS.Timeout
    let reconnectAttempts = 0
    const maxReconnectAttempts = 5

    const connectWebSocket = () => {
      try {
        console.log(`Attempting WebSocket connection (attempt ${reconnectAttempts + 1})...`)
        wsRef.current = new WebSocket('ws://localhost:8001/ws/mentor')

        wsRef.current.onopen = () => {
          console.log('✅ WebSocket connected successfully')
          setError(null)
          reconnectAttempts = 0
        }

        wsRef.current.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data)
            
            if (data.type === 'ai_text_chunk') {
              setCurrentStreamingText(prev => prev + data.data)
              setMessages(prev => {
                const lastMsg = prev[prev.length - 1]
                if (lastMsg && lastMsg.role === 'assistant' && !lastMsg.isComplete) {
                  return [
                    ...prev.slice(0, -1),
                    { ...lastMsg, content: lastMsg.content + data.data }
                  ]
                }
                return prev
              })
            } else if (data.type === 'ai_response_complete') {
              setIsStreaming(false)
              setMessages(prev => {
                const lastMsg = prev[prev.length - 1]
                if (lastMsg && lastMsg.role === 'assistant') {
                  return [
                    ...prev.slice(0, -1),
                    { ...lastMsg, isComplete: true }
                  ]
                }
                return prev
              })
              setCurrentStreamingText('')
            } else if (data.type === 'error') {
              setError(data.data)
              setIsStreaming(false)
            }
          } catch (err) {
            console.error('Error parsing WebSocket message:', err)
          }
        }

        wsRef.current.onerror = (error) => {
          console.error('❌ WebSocket error:', error)
          setError('Connection error - check if backend is running')
        }

        wsRef.current.onclose = () => {
          console.log('WebSocket disconnected')
          // Attempt to reconnect
          if (reconnectAttempts < maxReconnectAttempts) {
            reconnectAttempts++
            const delay = Math.min(1000 * Math.pow(2, reconnectAttempts - 1), 10000)
            console.log(`Reconnecting in ${delay}ms...`)
            reconnectTimeout = setTimeout(connectWebSocket, delay)
          } else {
            setError('Failed to connect to AI service after multiple attempts. Is the backend running?')
          }
        }
      } catch (err) {
        console.error('Failed to create WebSocket:', err)
        setError('Failed to connect to AI service')
      }
    }

    connectWebSocket()

    return () => {
      if (reconnectTimeout) clearTimeout(reconnectTimeout)
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [])

  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim()) return

    try {
      setError(null)
      setIsLoading(true)

      // Add user message
      const userMessage: Message = {
        id: `msg-${messageIdRef.current++}`,
        role: 'user',
        content: text,
        timestamp: Date.now(),
        isComplete: true
      }

      setMessages(prev => [...prev, userMessage])

      // Add empty assistant message for streaming
      const assistantMessage: Message = {
        id: `msg-${messageIdRef.current++}`,
        role: 'assistant',
        content: '',
        timestamp: Date.now(),
        isComplete: false
      }

      setMessages(prev => [...prev, assistantMessage])
      setIsStreaming(true)
      setCurrentStreamingText('')

      // Send message via WebSocket
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({
          type: 'text_message',
          data: text
        }))
      } else {
        throw new Error('WebSocket not connected')
      }

      setIsLoading(false)
    } catch (err) {
      console.error('Error sending message:', err)
      setError(err instanceof Error ? err.message : 'Failed to send message')
      setIsLoading(false)
      setIsStreaming(false)
    }
  }, [])

  const stopGeneration = useCallback(() => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'interrupt',
        data: ''
      }))
    }
    setIsStreaming(false)
  }, [])

  const clearMessages = useCallback(() => {
    setMessages([])
    setCurrentStreamingText('')
    setError(null)
  }, [])

  return {
    messages,
    isLoading,
    isStreaming,
    error,
    sendMessage,
    stopGeneration,
    clearMessages,
    currentStreamingText
  }
}
