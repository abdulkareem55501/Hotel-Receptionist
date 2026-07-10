/**
 * Chat Interface Component
 *
 * Handles user input and message sending
 * Includes voice input with speech-to-text and audio response playback
 */

import React, { useState, useRef } from 'react'
import VoiceButton from './VoiceButton'
import '../styles/ChatInterface.css'

function ChatInterface({ onSendMessage, isLoading, disabled, sessionId, apiUrl }) {
  const [message, setMessage] = useState('')
  const inputRef = useRef(null)
  const [voiceProcessing, setVoiceProcessing] = useState(false)

  // Send message on button click
  const handleSend = () => {
    if (message.trim() && !isLoading && !disabled) {
      onSendMessage(message)
      setMessage('')
      inputRef.current?.focus()
    }
  }

  // Send message on Enter key
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !isLoading && !disabled) {
      e.preventDefault()
      handleSend()
    }
  }

  // Handle voice message
  const handleVoiceMessage = (result) => {
    setVoiceProcessing(false)

    // Display transcribed text if available
    if (result.transcribed_text) {
      console.log('[Voice] Transcribed:', result.transcribed_text)
      setMessage(result.transcribed_text)
    }

    // Send the transcribed message
    if (result.transcribed_text) {
      onSendMessage(result.transcribed_text, result.session_id)
      setMessage('')
      inputRef.current?.focus()
    }
  }

  return (
    <div className="chat-interface">
      <div className="input-container">
        {/* Text Input */}
        <textarea
          ref={inputRef}
          className="message-input"
          placeholder="Ask me about rooms, availability, policies, or anything else..."
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          disabled={isLoading || disabled}
          rows="2"
        />

        {/* Control Buttons */}
        <div className="input-controls">
          {/* Voice Input Button */}
          <VoiceButton
            onVoiceMessage={handleVoiceMessage}
            sessionId={sessionId}
            apiUrl={apiUrl}
            disabled={isLoading || disabled || voiceProcessing}
          />

          {/* Send Button */}
          <button
            className="btn-send"
            onClick={handleSend}
            disabled={!message.trim() || isLoading || disabled || voiceProcessing}
            aria-label="Send message"
          >
            {isLoading ? (
              <>
                <span className="spinner-mini"></span> Sending...
              </>
            ) : (
              <>
                Send <span className="send-icon">→</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Hint Text */}
      <p className="input-hint">
        Press <kbd>Enter</kbd> to send, <kbd>Shift + Enter</kbd> for new line
      </p>
    </div>
  )
}

export default ChatInterface
