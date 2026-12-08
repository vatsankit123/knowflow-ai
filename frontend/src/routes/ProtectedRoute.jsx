// Redirects unauthenticated visitors to /login (TASK-008 step 4).
// The optional `roles` gate is a UI convenience ONLY: the backend enforces
// every permission (SEC-003), so bypassing this gate gains nothing.
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../auth/useAuth'
import { Spinner } from '../components/Feedback'

export default function ProtectedRoute({ roles }) {
  const { user, initializing, endedBy } = useAuth()
  const location = useLocation()

  if (initializing) return <Spinner label="Checking your session…" />
  if (!user) {
    // Remember the page only when the session expired, not after an explicit logout.
    const state = endedBy === 'logout' ? undefined : { from: location }
    return <Navigate to="/login" replace state={state} />
  }

  if (roles && !roles.includes(user.role)) {
    return (
      <div className="card notice">
        <h1>Not available for your role</h1>
        <p>
          This page is intended for {roles.join(' / ')} users. You are signed in as{' '}
          <strong>{user.role}</strong>.
        </p>
      </div>
    )
  }

  return <Outlet />
}
