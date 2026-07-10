/**
 * Footer Component
 *
 * Displays footer info and links
 */

import React from 'react'
import '../styles/Footer.css'

function Footer() {
  return (
    <footer className="footer">
      <div className="footer-container">
        <div className="footer-content">
          <p>&copy; 2026 NexCell Premium Hotel. AI Receptionist Powered by Claude & LangGraph.</p>
        </div>
        <div className="footer-status">
          <span className="status-indicator">🟢 All Systems Operational</span>
        </div>
      </div>
    </footer>
  )
}

export default Footer
