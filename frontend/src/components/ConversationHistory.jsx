/**
 * Conversation History Component
 *
 * Displays all messages in the conversation
 * Handles message formatting and tool indicators
 */

import React from 'react'
import '../styles/ConversationHistory.css'

function ConversationHistory({ messages }) {
  return (
    <div className="conversation-history">
      {messages.map((message, index) => (
        <div
          key={index}
          className={`message message-${message.role} ${message.isError ? 'message-error' : ''}`}
        >
          {/* Avatar */}
          <div className="message-avatar">
            {message.role === 'guest' ? '👤' : '🤖'}
          </div>

          {/* Message Content */}
          <div className="message-content">
            {/* Sender Name */}
            <div className="message-sender">
              {message.role === 'guest' ? 'You' : 'AI Receptionist'}
            </div>

            {/* Message Text */}
            <p className="message-text">{message.content}</p>

            {/* Tool Calls Indicator */}
            {message.toolCalls && message.toolCalls.length > 0 && (
              <div className="tool-indicator">
                <span className="tool-label">🔧 Tools used:</span>
                {message.toolCalls.map((tool, idx) => (
                  <span key={idx} className="tool-badge">
                    {tool.name}
                  </span>
                ))}
              </div>
            )}

            {/* Timestamp */}
            {message.timestamp && (
              <div className="message-timestamp">
                {new Date(message.timestamp).toLocaleTimeString([], {
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}

export default ConversationHistory
