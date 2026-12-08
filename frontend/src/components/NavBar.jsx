// Top navigation (TASK-008 step 6). Hiding the Categories link from
// non-admins is cosmetic; the backend rejects non-admin writes regardless.
import { NavLink, useNavigate } from 'react-router-dom'
import { isAdmin, useAuth } from '../auth/useAuth'

export default function NavBar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <NavLink to="/articles" className="brand">
          <span className="brand-mark" aria-hidden="true">
            K
          </span>
          KnowFlow <span className="brand-ai">AI</span>
        </NavLink>

        <nav className="nav-links" aria-label="Main">
          <NavLink to="/articles">Articles</NavLink>
          <NavLink to="/ask-ai">Ask AI</NavLink>
          {isAdmin(user) && <NavLink to="/categories">Categories</NavLink>}
        </nav>

        <div className="nav-user">
          <div className="nav-user-info">
            <span className="nav-user-name">{user?.name}</span>
            <span className={`role-chip role-${user?.role?.toLowerCase()}`}>{user?.role}</span>
          </div>
          <button type="button" className="btn btn-small btn-ghost" onClick={handleLogout}>
            Log out
          </button>
        </div>
      </div>
    </header>
  )
}
