/**
 * Header Component
 *
 * Displays hotel name, guest greeting, and status
 */

import React from 'react'
import '../styles/Header.css'

function Header({ guestName }) {
  return (
    <header className="header">
      <div className="header-container">
        {/* Logo/Hotel Name */}
        <div className="header-brand">
          <h1>🏨 NexCell Premium Hotel</h1>
          <p>AI-Powered Concierge Service</p>
        </div>

        {/* Guest Greeting */}
        {guestName && (
          <div className="header-guest">
            <p>Welcome, <strong>{guestName}</strong></p>
            <span className="status-badge">✓ Logged In</span>
          </div>
        )}

        {/* Status Indicator */}
        <div className="header-status">
          <span className="status-dot"></span>
          <span className="status-text">Live</span>
        </div>
      </div>
    </header>
  )
}

export default Header
