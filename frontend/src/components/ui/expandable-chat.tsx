import React, { useState, ReactNode } from 'react'
import { Bot, X, Minimize2, Maximize2, Mic, MicOff, Volume2, VolumeX } from 'lucide-react'

interface ExpandableChatProps {
  children: ReactNode
  isStreaming?: boolean
}

export const ExpandableChat: React.FC<ExpandableChatProps> = ({ 
  children, 
  isStreaming = false 
}) => {
  const [isExpanded, setIsExpanded] = useState(false)

  if (!isExpanded) {
    return (
      <div className="fixed bottom-6 right-6 z-50">
        <button
          onClick={() => setIsExpanded(true)}
          className={`
            w-16 h-16 rounded-full shadow-2xl transition-all duration-300 
            flex items-center justify-center text-white font-medium
            ${isStreaming 
              ? 'bg-gradient-to-r from-blue-500 to-purple-600 animate-pulse' 
              : 'bg-gradient-to-r from-indigo-500 to-purple-600 hover:scale-110'
            }
          `}
        >
          <Bot className="w-8 h-8" />
        </button>
      </div>
    )
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 w-96 h-[700px] bg-white rounded-2xl shadow-2xl border border-gray-200 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-500 to-purple-600 p-4 flex items-center justify-between text-white flex-shrink-0">
        <div className="flex items-center space-x-3">
          <div className={`w-3 h-3 rounded-full ${isStreaming ? 'bg-green-400 animate-pulse' : 'bg-white/70'}`} />
          <h3 className="font-semibold">AI Voice Mentor</h3>
        </div>
        <button
          onClick={() => setIsExpanded(false)}
          className="p-1 hover:bg-white/20 rounded-lg transition-colors"
        >
          <Minimize2 className="w-5 h-5" />
        </button>
      </div>

      {/* Chat Content */}
      <div className="flex-1 flex flex-col min-h-0">
        {children}
      </div>
    </div>
  )
}

export const ChatBody: React.FC<{ children: ReactNode }> = ({ children }) => (
  <div className="flex-1 overflow-y-auto p-4 bg-gray-50 min-h-0 w-full">
    {children}
  </div>
)

export const ChatFooter: React.FC<{ children: ReactNode }> = ({ children }) => (
  <div className="p-4 bg-white border-t border-gray-200">
    {children}
  </div>
)

interface MessageBubbleProps {
  role: 'user' | 'assistant'
  content: string
  isStreaming?: boolean
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({ 
  role, 
  content, 
  isStreaming = false 
}) => {
  const isUser = role === 'user'
  
  // Format content for better display
  const formatContent = (text: string) => {
    let result = text
      .replace(/\n/g, '<br />') // Convert newlines to breaks
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') // Bold
      .replace(/\*(.*?)\*/g, '<em>$1</em>') // Italic
      .replace(/`(.*?)`/g, '<code class="bg-gray-200 px-1 rounded">$1</code>') // Code
      .replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline hover:text-blue-800">$1</a>') // Markdown links
    
    // Handle bracket-wrapped URLs and bare URLs with proper query parameter support
    result = result.replace(/\[?(https?:\/\/[^\s\]<>]*)\]?/g, (match, url) => {
      // Skip if already wrapped in an anchor tag
      if (match.includes('<a href')) return match
      
      // Clean up the URL (remove trailing brackets if present)
      const cleanUrl = url.replace(/[\[\]]/g, '')
      
      // Only process if it looks like a valid URL
      if (cleanUrl.match(/^https?:\/\//)) {
        const displayText = cleanUrl
          .replace(/^https?:\/\/(www\.)?/, '')
          .replace(/\/$/, '')
          .substring(0, 50) + (cleanUrl.length > 50 ? '...' : '')
        
        return `<a href="${cleanUrl}" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline hover:text-blue-800">${displayText}</a>`
      }
      
      return match
    })
    
    result = result
      .replace(/^- (.*?)$/gm, '<li>$1</li>') // List items
      .replace(/(<li>.*<\/li>)/s, '<ul class="list-disc list-inside ml-2">$1</ul>') // Wrap in ul
    
    return result
  }
  
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4 w-full`}>
      <div className={`
        rounded-2xl px-4 py-3 shadow-sm
        ${isUser 
          ? 'bg-indigo-600 text-white max-w-[85%]' 
          : 'bg-white text-gray-800 border border-gray-200 max-w-[90%]'
        }
      `}>
        {!isUser && (
          <div className="flex items-center space-x-2 mb-2">
            <Bot className="w-4 h-4 text-indigo-600" />
            <span className="text-xs font-medium text-gray-500">AI Mentor</span>
            {isStreaming && (
              <div className="flex space-x-1">
                <div className="w-1 h-1 bg-indigo-600 rounded-full animate-bounce" />
                <div className="w-1 h-1 bg-indigo-600 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                <div className="w-1 h-1 bg-indigo-600 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
              </div>
            )}
          </div>
        )}
        <div 
          className="text-sm leading-relaxed whitespace-pre-wrap break-words overflow-hidden"
          dangerouslySetInnerHTML={{ __html: formatContent(content) }}
        />
      </div>
    </div>
  )
}