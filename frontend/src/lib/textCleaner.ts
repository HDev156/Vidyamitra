/**
 * Text cleaning utilities for AI Mentor
 * Handles markdown removal and link formatting
 */

export const cleanTextForSpeech = (text: string): string => {
  // Remove markdown symbols
  let cleaned = text
    .replace(/[#*_\-`>]/g, '')
    .replace(/\*\*(.*?)\*\*/g, '$1')  // Bold
    .replace(/\*(.*?)\*/g, '$1')      // Italic
    .replace(/`(.*?)`/g, '$1')        // Code
    .replace(/#{1,6}\s*/g, '')        // Headers
  
  // Convert links to natural speech
  cleaned = cleaned.replace(
    /\[([^\]]+)\]\(([^)]+)\)/g, 
    (_, text, url) => `${text} at ${url.replace(/https?:\/\/(www\.)?/, '')}`
  )
  
  // Convert lists to natural speech
  cleaned = cleaned
    .replace(/^\s*[-*+]\s+/gm, '')
    .replace(/^\s*\d+\.\s+/gm, '')
  
  // Clean up whitespace
  cleaned = cleaned
    .replace(/\n+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
  
  return cleaned
}

export const cleanTextForUI = (text: string): string => {
  // Remove excessive markdown but keep basic formatting
  let cleaned = text
    .replace(/#{1,6}\s*/g, '')  // Remove headers
    .replace(/^\s*[-*+]\s+/gm, '• ')  // Convert to bullets
    .replace(/^\s*\d+\.\s+/gm, '')
  
  return cleaned.trim()
}

export const makeLinksClickable = (text: string): string => {
  // Convert markdown links to HTML
  return text.replace(
    /\[([^\]]+)\]\(([^)]+)\)/g,
    '<a href="$2" target="_blank" class="text-blue-600 hover:underline">$1</a>'
  )
}

export const processMessageText = (text: string): string => {
  const cleaned = cleanTextForUI(text)
  return makeLinksClickable(cleaned)
}