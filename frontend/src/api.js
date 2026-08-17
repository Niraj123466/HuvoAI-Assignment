/**
 * api.js — fetch wrapper for the Northstar Homes backend.
 *
 * In development: requests go to /api/... which Vite proxies to localhost:8000.
 * In production: set VITE_API_BASE_URL to your deployed backend URL.
 */

const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

/**
 * Send a chat message.
 * @param {string} message - The user's message.
 * @param {string|null} sessionId - Existing session id, or null for a new session.
 * @returns {Promise<{session_id: string, reply: string}>}
 */
export async function sendMessage(message, sessionId = null) {
  const body = { message }
  if (sessionId) body.session_id = sessionId

  const res = await fetch(`${BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })

  if (!res.ok) {
    const err = await res.text()
    throw new Error(`Chat API error ${res.status}: ${err}`)
  }

  return res.json()
}

/**
 * Fetch post-conversation analytics for a session.
 * @param {string} sessionId
 * @returns {Promise<{analytics: object}>}
 */
export async function fetchAnalytics(sessionId) {
  const res = await fetch(`${BASE_URL}/api/analytics`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId }),
  })

  if (!res.ok) {
    const err = await res.text()
    throw new Error(`Analytics API error ${res.status}: ${err}`)
  }

  return res.json()
}
