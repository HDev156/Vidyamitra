/**
 * WebSocket service for AI Mentor real-time communication
 */

export interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

export interface WebSocketMessage {
  type: 'transcript_partial' | 'transcript_final' | 'ai_text_chunk' | 'ai_audio_chunk' | 'interrupt' | 'ready' | 'error'
  data: string
}

export class MentorWebSocket {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000

  constructor(
    private onMessage: (message: WebSocketMessage) => void,
    private onConnectionChange: (connected: boolean) => void
  ) {}

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket('ws://localhost:8001/ws/mentor')
        
        this.ws.onopen = () => {
          console.log('WebSocket connected')
          this.reconnectAttempts = 0
          this.onConnectionChange(true)
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data)
            this.onMessage(message)
          } catch (error) {
            console.error('Failed to parse WebSocket message:', error)
          }
        }

        this.ws.onclose = () => {
          console.log('WebSocket disconnected')
          this.onConnectionChange(false)
          this.handleReconnect()
        }

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error)
          reject(error)
        }

      } catch (error) {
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

  sendAudioChunk(audioData: string) {
    this.send({
      type: 'audio_chunk',
      data: audioData
    })
  }

  sendTextMessage(text: string) {
    this.send({
      type: 'text_message',
      data: text
    })
  }

  sendInterrupt() {
    this.send({
      type: 'interrupt',
      data: ''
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