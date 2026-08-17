/**
 * MessageBubble.jsx
 * Renders a single chat message as a styled bubble.
 * Supports 'user' and 'bot' roles.
 * Uses a Devanagari-compatible font inherited from the body.
 */

export default function MessageBubble({ role, text }) {
  const isUser = role === 'user'
  return (
    <div className={`message-row ${isUser ? 'message-row--user' : 'message-row--bot'}`}>
      {!isUser && (
        <div className="avatar avatar--bot" aria-hidden="true">A</div>
      )}
      <div className={`bubble ${isUser ? 'bubble--user' : 'bubble--bot'}`}>
        <p className="bubble__text">{text}</p>
      </div>
      {isUser && (
        <div className="avatar avatar--user" aria-hidden="true">Y</div>
      )}
    </div>
  )
}
