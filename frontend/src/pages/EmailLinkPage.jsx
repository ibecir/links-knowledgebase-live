import { useEffect, useState } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router'
import ErrorMessage from '../components/ErrorMessage.jsx'
import Spinner from '../components/Spinner.jsx'
import { useAuthStore } from '../context/authStore.js'

// Where the button in a share email leads: signs in as the person the email was sent to,
// replacing any current session, then shows the links shared with them.
export default function EmailLinkPage() {
  const email = useSearchParams()[0].get('email')
  const login = useAuthStore((s) => s.login)
  const navigate = useNavigate()
  const [error, setError] = useState(null)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (!email) return
    let ignore = false
    login(email)
      .then(() => {
        if (!ignore) navigate('/shared', { replace: true })
      })
      .catch((err) => {
        if (!ignore) setError(err.message)
      })
    return () => {
      ignore = true
    }
  }, [email, login, navigate, attempt])

  if (!email) return <Navigate to="/shared" replace />
  if (!error) return <Spinner label={`Signing in as ${email}…`} />
  return (
    <ErrorMessage
      message={error}
      onRetry={() => {
        setError(null)
        setAttempt((n) => n + 1)
      }}
    />
  )
}
