/**
 * api.js — centralised API client for the Kurv Kreatives backend.
 *
 * Usage:
 *   import { api } from './api.js'
 *   const products = await api.get('/products')
 *   const order    = await api.post('/orders', payload, true) // true = needs auth
 */

const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001'

// Clerk's getToken must be injected at runtime (from useAuth composable)
let _getToken = null

export function setTokenGetter(fn) {
  _getToken = fn
}

async function _authHeaders(requireAuth = false) {
  const headers = { 'Content-Type': 'application/json' }
  if (_getToken) {
    try {
      // Clerk's getToken can be a ref or a function; handle both
      const tokenFn = typeof _getToken === 'function' ? _getToken : _getToken.value
      const token = typeof tokenFn === 'function' ? await tokenFn() : null
      if (token) {
        headers['Authorization'] = `Bearer ${token}`
      } else if (requireAuth) {
        throw new Error('Not authenticated')
      }
    } catch (err) {
      if (requireAuth) throw err.message === 'Not authenticated' ? err : new Error('Not authenticated')
    }
  } else if (requireAuth) {
    throw new Error('Not authenticated')
  }
  return headers
}

async function _handleResponse(res) {
  if (!res.ok) {
    let msg = `API error ${res.status}`
    try { const j = await res.json(); msg = j.error || j.message || msg } catch {}
    throw new Error(msg)
  }
  return res.json()
}

export const api = {
  async get(path, auth = false) {
    const headers = await _authHeaders(auth)
    const res = await fetch(`${BASE}/api${path}`, { headers })
    return _handleResponse(res)
  },

  async post(path, body = {}, auth = false) {
    const headers = await _authHeaders(auth)
    const res = await fetch(`${BASE}/api${path}`, {
      method: 'POST',
      headers,
      body: JSON.stringify(body),
    })
    return _handleResponse(res)
  },

  async put(path, body = {}, auth = false) {
    const headers = await _authHeaders(auth)
    const res = await fetch(`${BASE}/api${path}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(body),
    })
    return _handleResponse(res)
  },

  async delete(path, auth = false) {
    const headers = await _authHeaders(auth)
    const res = await fetch(`${BASE}/api${path}`, { method: 'DELETE', headers })
    return _handleResponse(res)
  },
}
