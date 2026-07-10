/**
 * Booking Summary Component
 *
 * Displays current booking details
 * Shows confirmation code, dates, pricing, etc.
 */

import React, { useState } from 'react'
import '../styles/BookingSummary.css'

function BookingSummary({ booking }) {
  const [copied, setCopied] = useState(false)

  const handleCopyConfirmation = () => {
    navigator.clipboard.writeText(booking.confirmationCode)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  // Calculate number of nights
  const checkIn = new Date(booking.checkIn)
  const checkOut = new Date(booking.checkOut)
  const nights = Math.ceil((checkOut - checkIn) / (1000 * 60 * 60 * 24))

  return (
    <div className="booking-summary card">
      {/* Header */}
      <div className="booking-header">
        <h3>📋 Your Booking</h3>
        <span className="booking-badge">✓ Confirmed</span>
      </div>

      {/* Confirmation Code */}
      <div className="booking-section">
        <label>Confirmation Code</label>
        <div className="confirmation-code">
          <code>{booking.confirmationCode}</code>
          <button
            className="btn-copy"
            onClick={handleCopyConfirmation}
            title="Copy confirmation code"
          >
            {copied ? '✓ Copied' : '📋 Copy'}
          </button>
        </div>
      </div>

      {/* Dates */}
      <div className="booking-grid">
        <div className="booking-item">
          <label>Check-in</label>
          <p>{new Date(booking.checkIn).toLocaleDateString('en-US', {
            weekday: 'short',
            month: 'short',
            day: 'numeric'
          })}</p>
          <small>3:00 PM</small>
        </div>

        <div className="booking-item">
          <label>Check-out</label>
          <p>{new Date(booking.checkOut).toLocaleDateString('en-US', {
            weekday: 'short',
            month: 'short',
            day: 'numeric'
          })}</p>
          <small>11:00 AM</small>
        </div>

        <div className="booking-item">
          <label>Duration</label>
          <p>{nights} {nights === 1 ? 'night' : 'nights'}</p>
          <small>&nbsp;</small>
        </div>
      </div>

      {/* Pricing */}
      {booking.totalPrice && (
        <div className="booking-pricing">
          <div className="price-row">
            <span>Room Rate</span>
            <span>${(booking.totalPrice / nights).toFixed(2)}/night</span>
          </div>
          <div className="price-row">
            <span>Subtotal ({nights} nights)</span>
            <span>${booking.totalPrice.toFixed(2)}</span>
          </div>
          <div className="price-total">
            <strong>Total</strong>
            <strong>${booking.totalPrice.toFixed(2)}</strong>
          </div>
        </div>
      )}

      {/* Additional Info */}
      <div className="booking-footer">
        <p className="booking-note">
          📧 Confirmation details sent to your email
        </p>
        <p className="booking-contact">
          Need help? Call our concierge: <strong>+1-555-HOTEL-1</strong>
        </p>
      </div>
    </div>
  )
}

export default BookingSummary
