// Auth provider (TASK-008 step 3): login -> POST /auth/login, then
// GET /auth/me to confirm the session; token persisted in localStorage (ADR-004).
import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  UNAUTHORIZED_EVENT,
  clearStoredToken,
  getStoredToken,
  storeToken,
} from '../api/client'
import { authApi } from '../api/endpoints'
import { AuthContext } from './authContext'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  // Why the session ended: an explicit logout must not remember the last page
  // (the next person to sign in on this browser should not land on it).
  const [endedBy, setEndedBy] = useState(null)
  // If a token is already stored we must confirm it before rendering
  // protected pages; otherwise there is nothing to wait for.
  const [initializing, setInitializing] = useState(() => Boolean(getStoredToken()))

  useEffect(() => {
    if (!getStoredToken()) return undefined
    let cancelled = false
    authApi
      .me()
      .then((me) => {
        if (!cancelled) setUser(me)
      })
      .catch(() => {
        clearStoredToken()
      })
      .finally(() => {
        if (!cancelled) setInitializing(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  useEffect(() => {
    const onUnauthorized = () => {
      setUser(null)
      setEndedBy('expired')
    }
    window.addEventListener(UNAUTHORIZED_EVENT, onUnauthorized)
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, onUnauthorized)
  }, [])

  const login = useCallback(async (email, password) => {
    const result = await authApi.login(email, password)
    storeToken(result.access_token)
    const me = await authApi.me()
    setUser(me)
    setEndedBy(null)
    return me
  }, [])

  const logout = useCallback(() => {
    clearStoredToken()
    setUser(null)
    setEndedBy('logout')
  }, [])

  const value = useMemo(
    () => ({ user, initializing, endedBy, login, logout }),
    [user, initializing, endedBy, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
