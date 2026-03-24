import { useState, useRef, useCallback, useEffect } from 'react'

interface UseTextToSpeechReturn {
  isSpeaking: boolean
  isMuted: boolean
  speak: (text: string) => void
  stop: () => void
  toggleMute: () => void
  error: string | null
}

export const useTextToSpeech = (): UseTextToSpeechReturn => {
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [isMuted, setIsMuted] = useState(false)
  const [error, setError] = useState<string | null>(null)
  
  const ttsQueueRef = useRef<string[]>([])
  const isPlayingRef = useRef(false)
  const selectedVoiceRef = useRef<SpeechSynthesisVoice | null>(null)

  useEffect(() => {
    // Check if Speech Synthesis is supported
    if (!('speechSynthesis' in window)) {
      setError('Text-to-Speech not supported in this browser')
    }

    // Load voices
    const loadVoices = () => {
      const voices = window.speechSynthesis.getVoices()
      if (voices.length > 0 && !selectedVoiceRef.current) {
        const topTierVoices = ['Samantha', 'Google US English', 'Microsoft Aria Online', 'Victoria', 'Karen', 'Moira']
        for (const voiceName of topTierVoices) {
          const voice = voices.find(v => v.name.includes(voiceName))
          if (voice) {
            selectedVoiceRef.current = voice
            break
          }
        }
        if (!selectedVoiceRef.current) {
          selectedVoiceRef.current = voices.find(v => v.lang.startsWith('en')) || voices[0] || null
        }
      }
    }

    loadVoices()
    window.speechSynthesis.onvoiceschanged = loadVoices

    return () => {
      window.speechSynthesis.cancel()
      ttsQueueRef.current = []
      isPlayingRef.current = false
    }
  }, [])

  const cleanTextForSpeech = (text: string): string => {
    return text
      .replace(/\*\*/g, '') // Remove bold markers
      .replace(/\*/g, '') // Remove italic markers
      .replace(/`/g, '') // Remove code markers
      .replace(/#{1,6}\s*/g, '') // Remove headers
      .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '$1') // Convert links to text
      .replace(/https?:\/\/[^\s]+/g, '') // Remove URLs
      .replace(/\n+/g, ' ') // Replace newlines with spaces
      .replace(/\s+/g, ' ') // Normalize spaces
      .trim()
  }

  const playNext = useCallback(() => {
    if (ttsQueueRef.current.length === 0) {
      isPlayingRef.current = false
      setIsSpeaking(false)
      return
    }

    isPlayingRef.current = true
    const text = ttsQueueRef.current.shift()!
    
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.voice = selectedVoiceRef.current
    utterance.rate = 1.0
    utterance.pitch = 1.0
    utterance.volume = 1.0

    utterance.onstart = () => {
      setIsSpeaking(true)
    }

    utterance.onend = () => {
      setTimeout(() => playNext(), 50)
    }

    utterance.onerror = (event) => {
      console.error('TTS error:', event.error)
      playNext()
    }

    window.speechSynthesis.speak(utterance)
  }, [])

  const speak = useCallback((text: string) => {
    if (isMuted || !text.trim()) return

    const cleanText = cleanTextForSpeech(text)
    if (!cleanText || cleanText.length < 3) return

    // Prevent queue pile-up
    if (ttsQueueRef.current.length > 4) return

    ttsQueueRef.current.push(cleanText)
    
    if (!isPlayingRef.current) {
      playNext()
    }
  }, [isMuted, playNext])

  const stop = useCallback(() => {
    ttsQueueRef.current = []
    isPlayingRef.current = false
    window.speechSynthesis.cancel()
    setIsSpeaking(false)
  }, [])

  const toggleMute = useCallback(() => {
    setIsMuted(prev => {
      const newMuted = !prev
      if (newMuted) {
        ttsQueueRef.current = []
        isPlayingRef.current = false
        window.speechSynthesis.cancel()
        setIsSpeaking(false)
      }
      return newMuted
    })
  }, [])

  return {
    isSpeaking,
    isMuted,
    speak,
    stop,
    toggleMute,
    error
  }
}
