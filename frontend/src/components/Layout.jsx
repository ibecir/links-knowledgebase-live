import { useAuthStore } from '../context/authStore.js'

export default function Layout({ children }) {
  const user = useAuthStore((s) => s.user)
  const logout = useAuthStore((s) => s.logout)

  return (
    <>
      <header className="header">
        <div className="container header-inner">
          <span className="brand">Link Manager</span>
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
