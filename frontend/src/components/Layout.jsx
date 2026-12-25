import { Link, NavLink, useLocation } from 'react-router'
import { useAuthStore } from '../context/authStore.js'

export default function Layout({ children }) {
  const user = useAuthStore((s) => s.user)
  const logout = useAuthStore((s) => s.logout)
  const { pathname } = useLocation()
  // "Links" covers both of its tabs, / and /shared.
  const onLinks = pathname === '/' || pathname === '/shared'

  return (
    <>
      <header className="header">
        <div className="container header-inner">
          <span className="brand">Link Manager</span>
          {user && (
            <nav className="nav" aria-label="Main">
              <Link to="/" className={`nav-link${onLinks ? ' active' : ''}`} aria-current={onLinks ? 'page' : undefined}>
                Links
              </Link>
              <NavLink to="/questions" className="nav-link">
                Questions
              </NavLink>
              <NavLink to="/teams" className="nav-link">
                Teams
              </NavLink>
            </nav>
          )}
          {user && (
            <div className="header-user">
              <span className="header-email" title={user.email}>{user.email}</span>
              <button type="button" className="btn btn-secondary" onClick={logout}>
                Log out
              </button>
            </div>
          )}
        </div>
      </header>
      <main className="container main">{children}</main>
    </>
  )
}
