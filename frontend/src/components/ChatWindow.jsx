/**
 * ChatWindow.jsx
 * Main chat interface: message list, input bar, send button, end-conversation button.
 * Manages conversation state and session ID.
 */

import { useState, useEffect, useRef, useCallback } from 'react'
import MessageBubble from './MessageBubble'
import { sendMessage, fetchAnalytics } from '../api'

const WELCOME_MESSAGE = {
  role: 'bot',
  text: 'Connecting you to Ananya…',
  id: 'welcome',
}

export default function ChatWindow({ onAnalyticsReady }) {
  const [messages, setMessages] = useState([])
  const [sessionId, setSessionId] = useState(null)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [ending, setEnding] = useState(false)
  const [error, setError] = useState(null)
  const [conversationEnded, setConversationEnded] = useState(false)

  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Send the first message automatically to get the greeting
  useEffect(() => {
    startGreeting()
  }, [])

  async function startGreeting() {
    setLoading(true)
    setError(null)
    try {
      const data = await sendMessage('Hello', null)
      setSessionId(data.session_id)
      setMessages([{ role: 'bot', text: data.reply, id: Date.now() }])
    } catch (e) {
      const msg = e.message || ''
      if (msg.includes('429') || msg.includes('rate limit') || msg.includes('Rate limit')) {
        setError('API rate limit reached. Please wait 60 seconds and refresh the page.')
      } else {
        setError('Could not connect to the server. Is the backend running on port 8000?')
      }
    } finally {
      setLoading(false)
    }
  }

  const handleSend = useCallback(async () => {
    const text = input.trim()
    if (!text || loading || conversationEnded) return

    const userMsg = { role: 'user', text, id: Date.now() }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)
    setError(null)

    try {
      const data = await sendMessage(text, sessionId)
      if (!sessionId) setSessionId(data.session_id)
      setMessages(prev => [...prev, { role: 'bot', text: data.reply, id: Date.now() + 1 }])
    } catch (e) {
      setError('Something went wrong. Please try again.')
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }, [input, loading, sessionId, conversationEnded])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleEndConversation = async () => {
    if (!sessionId || ending) return
    setEnding(true)
    setError(null)
    try {
      const data = await fetchAnalytics(sessionId)
      setConversationEnded(true)
      onAnalyticsReady(data.analytics)
    } catch (e) {
      setError('Could not generate analytics. Please try again.')
    } finally {
      setEnding(false)
    }
  }

  return (
    <div className="chat-window">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header__brand">
          <div className="chat-header__logo">NH</div>
          <div>
            <h1 className="chat-header__title">Northstar Homes</h1>
            <p className="chat-header__subtitle">Ananya · AI Sales Assistant</p>
          </div>
        </div>
        <div className="chat-header__status">
          <span className="status-dot" />
          <span>Online</span>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages" id="chat-messages-list" role="log" aria-live="polite">
        {loading && messages.length === 0 && (
          <div className="typing-indicator">
            <span /><span /><span />
          </div>
        )}
        {messages.map(msg => (
          <MessageBubble key={msg.id} role={msg.role} text={msg.text} />
        ))}
        {loading && messages.length > 0 && (
          <div className="message-row message-row--bot">
            <div className="avatar avatar--bot">A</div>
            <div className="typing-indicator bubble bubble--bot">
              <span /><span /><span />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Error banner */}
      {error && (
        <div className="error-banner" role="alert">{error}</div>
      )}

      {/* Input bar */}
      <div className="chat-input-bar">
        <textarea
          ref={inputRef}
          id="chat-input"
          className="chat-input"
          placeholder={conversationEnded ? 'Conversation ended' : 'Type in English, Hindi, or Hinglish…'}
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading || conversationEnded}
          rows={1}
          aria-label="Chat message input"
        />
        <button
          id="send-btn"
          className="send-btn"
          onClick={handleSend}
          disabled={loading || !input.trim() || conversationEnded}
          aria-label="Send message"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </div>

      {/* End conversation */}
      {!conversationEnded && sessionId && (
        <div className="chat-footer">
          <button
            id="end-conversation-btn"
            className="end-btn"
            onClick={handleEndConversation}
            disabled={ending || messages.length < 2}
          >
            {ending ? 'Generating analytics…' : 'End Conversation & View Analytics'}
          </button>
        </div>
      )}
    </div>
  )
}
