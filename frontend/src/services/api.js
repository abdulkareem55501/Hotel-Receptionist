/**
 * API Service - Handles all backend communication
 *
 * Uses axios for HTTP requests
 * Provides methods for: sessions, chat, bookings, availability, etc.
 */

import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

// ============================================================================
// SESSION MANAGEMENT
// ============================================================================

/**
 * Initialize a new conversation session
 * @returns {Promise<{session_id: string, hotel_name: string, welcome_message: string}>}
 */
export const initializeSession = async () => {
  try {
    const response = await api.post('/api/session')
    return response.data
  } catch (error) {
    console.error('Session initialization failed:', error)
    throw error
  }
}

// ============================================================================
// CHAT
// ============================================================================

/**
 * Send a message and get agent response
 * @param {string} sessionId - Session ID
 * @param {string} message - User message
 * @returns {Promise<{response: string, tool_calls: array, session_id: string}>}
 */
export const sendMessage = async (sessionId, message) => {
  try {
    const response = await api.post('/api/chat', {
      session_id: sessionId,
      message: message,
    })
    return response.data
  } catch (error) {
    console.error('Chat request failed:', error)
    throw error
  }
}

/**
 * Get conversation history
 * @param {string} sessionId - Session ID
 * @returns {Promise<{messages: array, guest_name: string, current_state: string}>}
 */
export const getConversationHistory = async (sessionId) => {
  try {
    const response = await api.get(`/api/chat/history/${sessionId}`)
    return response.data
  } catch (error) {
    console.error('History retrieval failed:', error)
    throw error
  }
}

// ============================================================================
// AVAILABILITY
// ============================================================================

/**
 * Check room availability
 * @param {string} checkIn - Check-in date (YYYY-MM-DD)
 * @param {string} checkOut - Check-out date (YYYY-MM-DD)
 * @param {string} roomType - Optional room type
 * @param {number} maxPrice - Optional max price
 * @returns {Promise<{available_rooms: array, total_available: number}>}
 */
export const checkAvailability = async (checkIn, checkOut, roomType = null, maxPrice = null) => {
  try {
    const params = new URLSearchParams({
      check_in: checkIn,
      check_out: checkOut,
    })
    if (roomType) params.append('room_type', roomType)
    if (maxPrice) params.append('max_price', maxPrice)

    const response = await api.get(`/api/availability?${params}`)
    return response.data
  } catch (error) {
    console.error('Availability check failed:', error)
    throw error
  }
}

// ============================================================================
// BOOKINGS
// ============================================================================

/**
 * Create a new booking
 * @param {object} bookingData - Booking details
 * @returns {Promise<{booking_id: number, confirmation_code: string}>}
 */
export const createBooking = async (bookingData) => {
  try {
    const response = await api.post('/api/booking', bookingData)
    return response.data
  } catch (error) {
    console.error('Booking creation failed:', error)
    throw error
  }
}

// ============================================================================
// HOTEL INFO
// ============================================================================

/**
 * Get hotel information
 * @returns {Promise<{name: string, location: string, amenities: array}>}
 */
export const getHotelInfo = async () => {
  try {
    const response = await api.get('/api/hotel/info')
    return response.data
  } catch (error) {
    console.error('Hotel info retrieval failed:', error)
    throw error
  }
}

/**
 * Get all rooms
 * @returns {Promise<{rooms: array, total_rooms: number}>}
 */
export const getRooms = async () => {
  try {
    const response = await api.get('/api/rooms')
    return response.data
  } catch (error) {
    console.error('Rooms retrieval failed:', error)
    throw error
  }
}

// ============================================================================
// HEALTH CHECK
// ============================================================================

/**
 * Check backend health
 * @returns {Promise<{status: string, hotel: string}>}
 */
export const healthCheck = async () => {
  try {
    const response = await api.get('/health')
    return response.data
  } catch (error) {
    console.error('Health check failed:', error)
    throw error
  }
}

export default api
