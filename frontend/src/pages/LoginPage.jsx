// Login (TASK-008 step 7, AC-001). The demo-account quick-fill panel is
// shown in development builds only and fills the form; it does not log in.
import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { getErrorMessage } from '../api/client'
import { useAuth } from '../auth/useAuth'
import { ErrorMessage } from '../components/Feedback'

const DEMO_ACCOUNTS = [
  { role: 'ADMIN', email: 'admin@knowflow.local', password: 'AdminPass123!' },
  { role: 'EDITOR', email: 'editor@knowflow.local', password: 'EditorPass123!' },
  { role: 'VIEWER', email: 'viewer@knowflow.local', password: 'ViewerPass123!' },
]

export default function LoginPage() {
  const { user, initializing, login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const redirectTo = location.state?.from?.pathname || '/articles'

  if (!initializing && user) return <Navigate to={redirectTo} replace />

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!email.trim() || !password) {
      setError('Enter your email and password.')
      return
    }
    setError('')
    setSubmitting(true)
    try {
      await login(email.trim(), password)
      navigate(redirectTo, { replace: true })
    } catch (err) {
      setError(getErrorMessage(err))
      setSubmitting(false)
    }
  }

  return (
    <div className="login-wrap">
      <div className="login-card card">
        <div className="login-brand">
          <span className="brand-mark brand-mark-lg" aria-hidden="true">
            K
          </span>
          <h1>
            KnowFlow <span className="brand-ai">AI</span>
          </h1>
          <p className="muted">Your team&apos;s internal wiki, with a grounded Knowledge Agent.</p>
        </div>

        <form onSubmit={handleSubmit} noValidate>
          <ErrorMessage message={error} />
          <label className="field">
            <span>Email</span>
            <input
              type="email"
              autoComplete="username"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@company.com"
              autoFocus
            />
          </label>
          <label className="field">
            <span>Password</span>
            <input
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          <button type="submit" className="btn btn-primary btn-block" disabled={submitting}>
            {submitting ? 'Signing in…' : 'Sign in'}
          </button>
        </form>

        {import.meta.env.DEV && (
          <section className="demo-panel" aria-label="Demo accounts (development only)">
            <h2>Demo accounts</h2>
            <p className="muted small">Local development only. Click to fill the form.</p>
            <div className="demo-buttons">
              {DEMO_ACCOUNTS.map((account) => (
                <button
                  key={account.role}
                  type="button"
                  className="btn btn-small"
                  onClick={() => {
                    setEmail(account.email)
                    setPassword(account.password)
                    setError('')
                  }}
                >
                  {account.role}
                </button>
              ))}
            </div>
          </section>
        )}
      </div>
    </div>
  )
}
