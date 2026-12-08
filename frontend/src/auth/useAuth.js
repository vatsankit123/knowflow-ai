import { useContext } from 'react'
import { AuthContext } from './authContext'

export function useAuth() {
  const value = useContext(AuthContext)
  if (!value) {
    throw new Error('useAuth must be used inside <AuthProvider>.')
  }
  return value
}

// Cosmetic helpers only. The backend enforces every one of these rules
// (SEC-003); the UI merely avoids showing buttons that would be refused.
export function canManageContent(user) {
  return user?.role === 'ADMIN' || user?.role === 'EDITOR'
}

export function isAdmin(user) {
  return user?.role === 'ADMIN'
}
