/**
 * Main App Component
 *
 * Orchestrates the entire application:
 * - Session management
 * - Chat interface
 * - Booking display
 * - Conversation history
 * - Professional hotel aesthetic
 */

import React, { useState, useEffect, useRef } from 'react'
import './styles/theme.css'
import './styles/App.css'
import ChatInterface from './components/ChatInterface'
import BookingSummary from './components/BookingSummary'
import ConversationHistory from './components/ConversationHistory'
import Header from './components/Header'
import Footer from './components/Footer'
import { initializeSession, sendMessage } from './services/api'

function App() {
  // ========================================================================
  // STATE
  // ========================================================================

  const [sessionId, setSessionId] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [messages, setMessages] = useState([])
  const [currentBooking, setCurrentBooking] = useState(null)
  const [guestName, setGuestName] = useState(null)
  const [isSendingMessage, setIsSendingMessage] = useState(false)
  const messagesEndRef = useRef(null)

  // ========================================================================
  // LIFECYCLE: Initialize Session
  // ========================================================================

  useEffect(() => {
    const initApp = async () => {
      try {
        setLoading(true)
        setError(null)

        // Initialize session
        const sessionData = await initializeSession()
        setSessionId(sessionData.session_id)

        // Add welcome message
        setMessages([
          {
            role: 'agent',
            content: sessionData.welcome_message,
            timestamp: new Date().toISOString(),
          },
        ])

        console.log('✅ Session initialized:', sessionData.session_id)
      } catch (err) {
        console.error('❌ Initialization failed:', err)
        setError('Failed to initialize session. Please refresh the page.')
      } finally {
        setLoading(false)
      }
    }

    initApp()
  }, [])

  // ========================================================================
  // AUTO-SCROLL TO LATEST MESSAGE
  // ========================================================================

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // ========================================================================
  // SEND MESSAGE HANDLER
  // ========================================================================

  const handleSendMessage = async (userMessage) => {
    if (!userMessage.trim() || !sessionId || isSendingMessage) {
      return
    }

    try {
      setIsSendingMessage(true)
      setError(null)

      // Add user message to display
      const userMsg = {
        role: 'guest',
        content: userMessage,
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, userMsg])

      // Send to backend
      const response = await sendMessage(sessionId, userMessage)

      // Add agent response
      const agentMsg = {
        role: 'agent',
        content: response.response,
        timestamp: new Date().toISOString(),
        toolCalls: response.tool_calls || [],
      }
      setMessages((prev) => [...prev, agentMsg])

      // Update guest info and booking from memory state
      if (response.memory_state) {
        const memory = response.memory_state
        setGuestName(memory.guest_name)

        if (memory.booking_state?.confirmation_code) {
          setCurrentBooking({
            confirmationCode: memory.booking_state.confirmation_code,
            bookingId: memory.booking_state.booking_id,
            roomId: memory.booking_state.room_id,
            totalPrice: memory.booking_state.total_price,
            checkIn: memory.check_in_date,
            checkOut: memory.check_out_date,
          })
        }
      }

      console.log('✅ Message sent and response received')
    } catch (err) {
      console.error('❌ Send message failed:', err)
      setError('Failed to send message. Please try again.')

      // Add error message
      const errorMsg = {
        role: 'agent',
        content: '❌ I encountered an error processing your message. Please try again.',
        timestamp: new Date().toISOString(),
        isError: true,
      }
      setMessages((prev) => [...prev, errorMsg])
    } finally {
      setIsSendingMessage(false)
    }
  }

  // ========================================================================
  // RENDER
  // ========================================================================

  if (loading) {
    return (
      <div className="app app-loading">
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <h1>NexCell Premium Hotel</h1>
          <p>Initializing AI Receptionist...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="app">
      {/* Header */}
      <Header guestName={guestName} />

      {/* Main Container */}
      <div className="app-container">
        {/* Left: Chat Interface */}
        <div className="app-main">
          {/* Error Alert */}
          {error && (
            <div className="alert alert-error">
              <span>⚠️</span>
              <div>
                <strong>Error</strong>
                <p>{error}</p>
              </div>
            </div>
          )}

          {/* Conversation History */}
          <ConversationHistory messages={messages} />
          <div ref={messagesEndRef} />

          {/* Chat Input */}
          <ChatInterface
            onSendMessage={handleSendMessage}
            isLoading={isSendingMessage}
            disabled={!sessionId}
            sessionId={sessionId}
            apiUrl={import.meta.env.VITE_API_URL}
          />
        </div>

        {/* Right: Sidebar */}
        <div className="app-sidebar">
          {/* Booking Summary */}
          {currentBooking && <BookingSummary booking={currentBooking} />}

          {/* Quick Info */}
          <div className="info-card">
            <h3>✨ Tips</h3>
            <ul>
              <li>Ask about availability for specific dates</li>
              <li>Request room recommendations</li>
              <li>Ask about hotel amenities</li>
              <li>Manage your booking</li>
            </ul>
          </div>

          {/* Session Info */}
          <div className="info-card">
            <h3>Session</h3>
            <p style={{ fontSize: '0.85rem', wordBreak: 'break-all', color: '#5a6c7d' }}>
              ID: {sessionId?.substring(0, 8)}...
            </p>
            <p style={{ fontSize: '0.85rem', marginTop: '0.5rem', color: '#5a6c7d' }}>
              Messages: {messages.length}
            </p>
          </div>
        </div>
      </div>

      {/* Footer */}
      <Footer />
    </div>
  )
}

export default App
