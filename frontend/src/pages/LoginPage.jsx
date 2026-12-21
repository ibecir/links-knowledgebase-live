import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import { useAuthStore } from '../context/authStore.js'

export default function LoginPage() {
  const login = useAuthStore((s) => s.login)
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    try {
      await login(email)
      // Once the token is stored, the /login route redirects to the links page.
    } catch (err) {
      setError(err.message)
      setLoading(false)
    }
  }

  return (
    <section className="card login-card">
      <h1 className="page-title">Sign in</h1>
      <p className="muted">Enter your email to see your links. No password needed.</p>
      <form onSubmit={handleSubmit} className="form" noValidate>
        <label htmlFor="email" className="label">Email</label>
        <input
          id="email"
          type="email"
          className="input"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="you@example.com"
          autoComplete="email"
          required
          autoFocus
        />
        <ErrorMessage message={error} />
        <button type="submit" className="btn btn-primary" disabled={loading || !email.trim()}>
          {loading ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
    </section>
  )
}
