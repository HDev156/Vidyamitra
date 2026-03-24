/**
 * Real-time WebSocket client for AI Mentor
 * Handles full duplex streaming communication
 */

export interface RealtimeMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: number
  isComplete?: boolean
}

export interface WebSocketEvent {
  type: 'transcript_partial' | 'transcript_final' | 'ai_text_chunk' | 'ai_audio_chunk' | 'interrupt' | 'ready' | 'error'
  data: string
}

export class RealtimeWebSocket {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private isConnecting = false

  constructor(
    private onEvent: (event: WebSocketEvent) => void,
    private onConnectionChange: (connected: boolean) => void
  ) {}

  async connect(): Promise<void> {
    if (this.isConnecting || (this.ws && this.ws.readyState === WebSocket.OPEN)) {
      return
    }

    this.isConnecting = true

    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket('ws://localhost:8001/ws/mentor')
        
        this.ws.onopen = () => {
          console.log('Real-time WebSocket connected')
          this.reconnectAttempts = 0
          this.isConnecting = false
          this.onConnectionChange(true)
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketEvent = JSON.parse(event.data)
            this.onEvent(message)
          } catch (error) {
            console.error('Failed to parse WebSocket message:', error)
          }
        }

        this.ws.onclose = () => {
          console.log('Real-time WebSocket disconnected')
          this.isConnecting = false
          this.onConnectionChange(false)
          this.handleReconnect()
        }

        this.ws.onerror = (error) => {
          console.error('Real-time WebSocket error:', error)
          this.isConnecting = false
          reject(error)
        }

      } catch (error) {
        this.isConnecting = false
        reject(error)
      }
    })
  }

  private handleReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(`Attempting to reconnect... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`)
      
      setTimeout(() => {
        this.connect().catch(console.error)
      }, this.reconnectDelay * this.reconnectAttempts)
    }
  }

  // Audio streaming methods
  sendAudioChunk(audioData: string) {
    this.send({
      type: 'audio_chunk',
      data: audioData
    })
  }

  startListening() {
    this.send({
      type: 'start_listening',
      data: ''
    })
  }

  stopListening() {
    this.send({
      type: 'stop_listening', 
      data: ''
    })
  }

  // Text messaging
  sendTextMessage(text: string) {
    this.send({
      type: 'text_message',
      data: text
    })
  }

  // Interrupt AI
  sendInterrupt() {
    this.send({
      type: 'interrupt',
      data: ''
    })
  }

  private send(message: any) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message))
    } else {
      console.warn('WebSocket not connected, message not sent:', message)
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }
}