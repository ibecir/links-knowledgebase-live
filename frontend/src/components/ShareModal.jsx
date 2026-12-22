import { useState } from 'react'
import { useShares } from '../hooks/useShares.js'
import { useTeams } from '../hooks/useTeams.js'
import ErrorMessage from './ErrorMessage.jsx'
import Modal from './Modal.jsx'
import Spinner from './Spinner.jsx'

const PERSON = 'person'

function PermissionOptions() {
  return (
    <>
      <option value="view">Can view</option>
      <option value="edit">Can edit</option>
    </>
  )
}

// Shares one of the user's own links with people and teams, and lists its shares.
export default function ShareModal({ linkId, linkName, onClose }) {
  const { shares, loading, error, reload, addShare, updateShare, removeShare } = useShares(linkId)
  const { teams, loading: teamsLoading, error: teamsError, reload: reloadTeams } = useTeams()
  const [target, setTarget] = useState(PERSON) // PERSON or a team id
  const [email, setEmail] = useState('')
  const [permission, setPermission] = useState('view')
  const [busy, setBusy] = useState(false)
  const [actionError, setActionError] = useState(null)

  const availableTeams = teams.filter((team) => !shares.some((s) => s.team?.id === team.id))

  async function run(action) {
    setBusy(true)
    setActionError(null)
    try {
      await action()
    } catch (err) {
      setActionError(err.message)
    } finally {
      setBusy(false)
    }
  }

  function handleSubmit(event) {
    event.preventDefault()
    run(async () => {
      await addShare({ ...(target === PERSON ? { email } : { team_id: Number(target) }), permission })
      setTarget(PERSON)
      setEmail('')
    })
  }

  let content
  if (loading || teamsLoading) {
    content = <Spinner label="Loading shares…" />
  } else if (error || teamsError) {
    content = (
      <ErrorMessage
        message={error || teamsError}
        onRetry={() => {
          reload()
          reloadTeams()
        }}
      />
    )
  } else {
    content = (
      <>
        <form className="inline-form" onSubmit={handleSubmit} noValidate>
          <div className="field">
            <label htmlFor={`share-target-${linkId}`} className="label">Share with</label>
            <select
              id={`share-target-${linkId}`}
              className="input"
              value={target}
              onChange={(e) => setTarget(e.target.value)}
              autoFocus // the form appears after loading, when the modal is already open
            >
              <option value={PERSON}>A person</option>
              {availableTeams.map((team) => (
                <option key={team.id} value={team.id}>
                  Team: {team.name}
                </option>
              ))}
            </select>
          </div>
          {target === PERSON && (
            <div className="field">
              <label htmlFor={`share-email-${linkId}`} className="label">Email</label>
              <input
                id={`share-email-${linkId}`}
                type="email"
                className="input"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="person@example.com"
              />
            </div>
          )}
          <div className="field">
            <label htmlFor={`share-permission-${linkId}`} className="label">Permission</label>
            <select
              id={`share-permission-${linkId}`}
              className="input"
              value={permission}
              onChange={(e) => setPermission(e.target.value)}
            >
              <PermissionOptions />
            </select>
          </div>
          <button type="submit" className="btn btn-primary" disabled={busy || (target === PERSON && !email.trim())}>
            {busy ? 'Saving…' : 'Share'}
          </button>
        </form>
        <ErrorMessage message={actionError} />
        {shares.length === 0 ? (
          <p className="muted">Not shared with anyone yet.</p>
        ) : (
          <ul className="row-list">
            {shares.map((share) => {
              const name = share.user ? share.user.email : `Team: ${share.team.name}`
              return (
                <li key={share.id} className="row">
                  <span className="row-name">{name}</span>
                  <select
                    className="input"
                    aria-label={`Permission for ${name}`}
                    value={share.permission}
                    onChange={(e) => run(() => updateShare(share.id, e.target.value))}
                    disabled={busy}
                  >
                    <PermissionOptions />
                  </select>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    aria-label={`Stop sharing with ${name}`}
                    onClick={() => run(() => removeShare(share.id))}
                    disabled={busy}
                  >
                    Remove
                  </button>
                </li>
              )
            })}
          </ul>
        )}
      </>
    )
  }

  return (
    <Modal title={`Share “${linkName}”`} onClose={onClose}>
      {content}
      <div className="actions">
        <button type="button" className="btn btn-secondary" onClick={onClose}>
          Done
        </button>
      </div>
    </Modal>
  )
}
