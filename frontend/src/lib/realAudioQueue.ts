/**
 * Real audio queue system for streaming TTS playback
 * No delays, no mocking - immediate real audio playback
 */

export class RealAudioQueue {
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

    // Resume context if suspended (required by browsers)
    if (this.audioContext.state === 'suspended') {
      await this.audioContext.resume()
    }
  }

  async playRealAudioChunk(base64Audio: string) {
    await this.initialize()
    
    if (!this.audioContext) return

    try {
      // Decode real audio chunk from Cartesia
      const audioBuffer = await this.decodeRealAudio(base64Audio)
      
      // Add to real queue
      this.audioQueue.push(audioBuffer)

      // Start processing if not already playing
      if (!this.isPlaying) {
        this.processRealQueue()
      }
    } catch (error) {
      console.error('Error playing real audio chunk:', error)
    }
  }

  private async decodeRealAudio(base64Audio: string): Promise<AudioBuffer> {
    if (!this.audioContext) throw new Error('Audio context not initialized')

    try {
      // Decode real base64 audio from Cartesia
      const binaryString = window.atob(base64Audio)
      const arrayBuffer = new ArrayBuffer(binaryString.length)
      const uint8Array = new Uint8Array(arrayBuffer)
      
      for (let i = 0; i < binaryString.length; i++) {
        uint8Array[i] = binaryString.charCodeAt(i)
      }

      // Decode real PCM audio data
      const audioBuffer = await this.audioContext.decodeAudioData(arrayBuffer)
      return audioBuffer
      
    } catch (error) {
      console.error('Error decoding real audio:', error)
      
      // Fallback: create silent buffer if decoding fails
      const fallbackBuffer = this.audioContext.createBuffer(1, 4410, 44100) // 100ms silence
      return fallbackBuffer
    }
  }

  private processRealQueue() {
    if (this.audioQueue.length === 0 || !this.audioContext) {
      this.isPlaying = false
      this.onPlayingChange?.(false)
      return
    }

    this.isPlaying = true
    this.onPlayingChange?.(true)

    const audioBuffer = this.audioQueue.shift()!
    
    // Create real buffer source
    const source = this.audioContext.createBufferSource()
    source.buffer = audioBuffer
    source.connect(this.audioContext.destination)
    
    this.currentSource = source

    // Calculate real timing for seamless playback
    const currentTime = this.audioContext.currentTime
    const startTime = Math.max(currentTime, this.nextStartTime)
    
    // Start real audio playback
    source.start(startTime)
    this.nextStartTime = startTime + audioBuffer.duration

    // Process next real chunk when this one ends
    source.onended = () => {
      this.currentSource = null
      this.processRealQueue()
    }
  }

  // Immediate stop for real interrupts
  stopRealAudioImmediately() {
    // Stop current real audio
    if (this.currentSource) {
      try {
        this.currentSource.stop()
        this.currentSource.disconnect()
      } catch (e) {
        // Ignore errors from already stopped sources
      }
      this.currentSource = null
    }

    // Clear real queue
    this.audioQueue = []
    this.isPlaying = false
    this.onPlayingChange?.(false)
    
    // Reset real timing
    if (this.audioContext) {
      this.nextStartTime = this.audioContext.currentTime
    }
  }

  getRealQueueLength(): number {
    return this.audioQueue.length
  }

  isReallyPlaying(): boolean {
    return this.isPlaying
  }
}