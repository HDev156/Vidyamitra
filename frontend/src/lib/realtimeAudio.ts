/**
 * Real-time audio manager for streaming TTS playback
 * Handles immediate playback with queuing and interrupt support
 */

export class RealtimeAudioManager {
  private audioContext: AudioContext | null = null
  private audioQueue: AudioBuffer[] = []
  private isPlaying = false
  private currentSource: AudioBufferSourceNode | null = null
  private nextStartTime = 0
  private onPlayingChange?: (playing: boolean) => void

  constructor(onPlayingChange?: (playing: boolean) => void) {
    this.onPlayingChange = onPlayingChange
  }

  async initialize() {
    if (!this.audioContext) {
      this.audioContext = new (window.AudioContext || (window as any).webkitAudioContext)({
        sampleRate: 44100
      })
      this.nextStartTime = this.audioContext.currentTime
    }

    // Resume context if suspended
    if (this.audioContext.state === 'suspended') {
      await this.audioContext.resume()
    }
  }

  async playAudioChunk(base64Audio: string) {
    await this.initialize()
    
    if (!this.audioContext) return

    try {
      // Decode audio chunk
      const audioBuffer = await this.decodeAudioChunk(base64Audio)
      
      // Add to queue
      this.audioQueue.push(audioBuffer)

      // Start processing if not already playing
      if (!this.isPlaying) {
        this.processAudioQueue()
      }
    } catch (error) {
      console.error('Error playing audio chunk:', error)
    }
  }

  private async decodeAudioChunk(base64Audio: string): Promise<AudioBuffer> {
    if (!this.audioContext) throw new Error('Audio context not initialized')

    // For mock data, create a simple tone
    // In real implementation, decode actual audio from Cartesia
    const sampleRate = 44100
    const duration = 0.5 // 500ms chunks
    const frameCount = sampleRate * duration
    
    const audioBuffer = this.audioContext.createBuffer(1, frameCount, sampleRate)
    const channelData = audioBuffer.getChannelData(0)
    
    // Generate a simple tone (replace with actual audio decoding)
    for (let i = 0; i < frameCount; i++) {
      channelData[i] = Math.sin(2 * Math.PI * 440 * i / sampleRate) * 0.1
    }
    
    return audioBuffer
  }

  private processAudioQueue() {
    if (this.audioQueue.length === 0 || !this.audioContext) {
      this.isPlaying = false
      this.onPlayingChange?.(false)
      return
    }

    this.isPlaying = true
    this.onPlayingChange?.(true)

    const audioBuffer = this.audioQueue.shift()!
    
    // Create buffer source
    const source = this.audioContext.createBufferSource()
    source.buffer = audioBuffer
    source.connect(this.audioContext.destination)
    
    this.currentSource = source

    // Calculate timing for seamless playback
    const currentTime = this.audioContext.currentTime
    const startTime = Math.max(currentTime, this.nextStartTime)
    
    source.start(startTime)
    this.nextStartTime = startTime + audioBuffer.duration

    // Process next chunk when this one ends
    source.onended = () => {
      this.currentSource = null
      this.processAudioQueue()
    }
  }

  // Immediate stop for interrupts
  stopImmediately() {
    // Stop current audio
    if (this.currentSource) {
      try {
        this.currentSource.stop()
        this.currentSource.disconnect()
      } catch (e) {
        // Ignore errors from already stopped sources
      }
      this.currentSource = null
    }

    // Clear queue
    this.audioQueue = []
    this.isPlaying = false
    this.onPlayingChange?.(false)
    
    // Reset timing
    if (this.audioContext) {
      this.nextStartTime = this.audioContext.currentTime
    }
  }

  getQueueLength(): number {
    return this.audioQueue.length
  }

  isCurrentlyPlaying(): boolean {
    return this.isPlaying
  }
}