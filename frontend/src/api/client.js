// Axios instance + bearer-token interceptor (TASK-008 step 2, ADR-004).
//
// The token lives in browser localStorage (ADR-004: accepted for a local
// demo; the documented production alternative is an HTTP-only cookie).
// The token and Authorization header are never logged.
import axios from 'axios'

export const TOKEN_STORAGE_KEY = 'knowflow.token'
export const UNAUTHORIZED_EVENT = 'knowflow:unauthorized'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export function getStoredToken() {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY)
  } catch {
    return null
  }
}

export function storeToken(token) {
  try {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token)
  } catch {
    // Storage unavailable (private mode etc.): the session just won't persist.
  }
}

export function clearStoredToken() {
  try {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY)
  } catch {
    // Nothing to clear.
  }
}

const client = axios.create({
  baseURL,
  headers: { 'Content-Type': 'application/json' },
})

client.interceptors.request.use((config) => {
  const token = getStoredToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    // An expired/invalid token on a protected call ends the session. The
    // login call itself also returns 401 for bad credentials, so skip it.
    const isLogin = error.config?.url?.endsWith('/auth/login')
    if (error.response?.status === 401 && !isLogin) {
      clearStoredToken()
      window.dispatchEvent(new Event(UNAUTHORIZED_EVENT))
    }
    return Promise.reject(error)
  },
)

// Backend error shape (SEC-006): { error: { code, message } }
export function getErrorMessage(error) {
  const apiMessage = error?.response?.data?.error?.message
  if (apiMessage) return apiMessage
  if (error?.response) return `Request failed (HTTP ${error.response.status}).`
  if (error?.code === 'ERR_NETWORK') {
    return 'Cannot reach the KnowFlow API. Is the backend running on http://localhost:8000?'
  }
  return 'Something went wrong. Please try again.'
}

export default client
