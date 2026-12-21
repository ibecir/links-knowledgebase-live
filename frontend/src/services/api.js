// Every HTTP call in the app goes through this file.
import { useAuthStore } from '../context/authStore.js'

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api'

// FastAPI errors are {"detail": "..."}; validation errors are {"detail": [{msg, ...}]}.
function errorMessage(body, status) {
  const detail = body?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d) => d.msg?.replace(/^Value error, /, '') ?? 'Invalid value').join('. ')
  }
  return `Request failed (${status})`
}

// GET requests currently in flight, keyed by token + path. A second identical GET
// made before the first one finishes (e.g. React StrictMode running an effect twice
// in development) reuses the same promise instead of hitting the API again.
const inFlight = new Map()

function request(path, options = {}) {
  if (options.method && options.method !== 'GET') return send(path, options)

  const key = `${useAuthStore.getState().token ?? ''} ${path}`
  if (!inFlight.has(key)) {
    inFlight.set(key, send(path, options).finally(() => inFlight.delete(key)))
  }
  return inFlight.get(key)
}

async function send(path, { method = 'GET', body } = {}) {
  const headers = {}
  const token = useAuthStore.getState().token
  if (token) headers.Authorization = `Bearer ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new Error('Cannot reach the server. Please try again.')
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)

  if (!response.ok) {
    // An expired or invalid session: drop it, the protected route sends the user to login.
    if (response.status === 401 && token) useAuthStore.getState().logout()
    throw new Error(errorMessage(data, response.status))
  }
  return data
}

// Auth
export const login = (email) => request('/auth/login', { method: 'POST', body: { email } })
export const getMe = () => request('/auth/me')

// Links
export const getLinks = () => request('/links')
export const getLink = (id) => request(`/links/${id}`)
export const createLink = (data) => request('/links', { method: 'POST', body: data })
export const updateLink = (id, data) => request(`/links/${id}`, { method: 'PATCH', body: data })
export const deleteLink = (id) => request(`/links/${id}`, { method: 'DELETE' })
