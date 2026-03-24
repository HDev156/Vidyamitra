/**
 * Audio player for streaming TTS chunks
 * Handles queuing and seamless playback
 */

export class StreamingAudioPlayer {
  private audioContext: AudioContext | null = null
  private audioQueue: Float32Array[] = []
  private isPlaying = false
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

    // Resume context if suspended (required by some browsers)
    if (this.audioContext.state === 'suspended') {
      await this.audioContext.resume()
    }
  }

  async playAudioChunk(base64Audio: string) {
    await this.initialize()
    
    if (!this.audioContext) return

    try {
      // Decode base64 to audio buffer
      const audioBuffer = this.decodeBase64Audio(base64Audio)
      this.audioQueue.push(audioBuffer)

      if (!this.isPlaying) {
        this.processQueue()
      }
    } catch (error) {
      console.error('Error playing audio chunk:', error)
    }
  }

  private decodeBase64Audio(base64Audio: string): Float32Array {
    // Decode base64 to binary
    const binaryString = window.atob(base64Audio)
    const int16Buffer = new Int16Array(binaryString.length / 2)
    
    // Convert binary to Int16Array
    const dataView = new DataView(new ArrayBuffer(binaryString.length))
    for (let i = 0; i < binaryString.length; i++) {
      dataView.setUint8(i, binaryString.charCodeAt(i))
    }
    
    for (let i = 0; i < int16Buffer.length; i++) {
      int16Buffer[i] = dataView.getInt16(i * 2, true)
    }

    // Convert to Float32Array (Web Audio API format)
    const float32Buffer = new Float32Array(int16Buffer.length)
    for (let i = 0; i < int16Buffer.length; i++) {
      float32Buffer[i] = int16Buffer[i] / 32768.0
    }

    return float32Buffer
  }

  private async processQueue() {
    if (this.audioQueue.length === 0 || !this.audioContext) {
      this.isPlaying = false
      this.onPlayingChange?.(false)
      return
    }

    this.isPlaying = true
    this.onPlayingChange?.(true)

    const float32Buffer = this.audioQueue.shift()!
    
    // Create audio buffer
    const audioBuffer = this.audioContext.createBuffer(1, float32Buffer.length, 44100)
    audioBuffer.getChannelData(0).set(float32Buffer)

    // Create buffer source
    const source = this.audioContext.createBufferSource()
    source.buffer = audioBuffer
    source.connect(this.audioContext.destination)

    // Schedule playback
    const currentTime = this.audioContext.currentTime
    const startTime = Math.max(currentTime, this.nextStartTime)
    
    source.start(startTime)
    this.nextStartTime = startTime + audioBuffer.duration

    // Process next chunk when this one ends
    source.onended = () => {
      this.processQueue()
    }
  }

  stop() {
    this.audioQueue = []
    this.isPlaying = false
    this.onPlayingChange?.(false)
    
    if (this.audioContext) {
      this.nextStartTime = this.audioContext.currentTime
    }
  }

  getQueueLength(): number {
    return this.audioQueue.length
  }
}