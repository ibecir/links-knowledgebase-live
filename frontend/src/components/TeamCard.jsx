import { useState } from 'react'
import { useAuthStore } from '../context/authStore.js'
import ErrorMessage from './ErrorMessage.jsx'
import TeamForm from './TeamForm.jsx'

// A team the user belongs to. The owner manages it; other members can only leave.
export default function TeamCard({ team, onRename, onDelete, onAddMember, onRemoveMember, onLeave }) {
  const user = useAuthStore((s) => s.user)
  const isOwner = team.owner_id === user?.id
  const [renaming, setRenaming] = useState(false)
  const [confirming, setConfirming] = useState(null) // {text, label, action}
  const [email, setEmail] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function run(action) {
    setBusy(true)
    setError(null)
    try {
      await action()
      setConfirming(null)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  function askToConfirm(confirmation) {
    setError(null)
    setConfirming(confirmation)
  }

  function handleAddMember(event) {
    event.preventDefault()
    run(async () => {
      await onAddMember(team.id, email)
      setEmail('')
    })
  }

  if (renaming) {
    return (
      <article className="card link-card">
        <h2 className="link-title">Rename team</h2>
        <TeamForm
          initialName={team.name}
          submitLabel="Save"
          onSubmit={async (name) => {
            await onRename(team.id, name)
            setRenaming(false)
          }}
          onCancel={() => setRenaming(false)}
        />
      </article>
    )
  }

  return (
    <article className="card link-card">
      <h2 className="link-title">{team.name}</h2>
      <ul className="row-list">
        {team.members.map((member) => (
          <li key={member.id} className="row">
            <span className="row-name">
              {member.email}
              {member.id === team.owner_id && <span className="muted"> · Owner</span>}
            </span>
            {isOwner && member.id !== team.owner_id && (
              <button
                type="button"
                className="btn btn-secondary"
                aria-label={`Remove ${member.email}`}
                onClick={() =>
                  askToConfirm({
                    text: `Remove ${member.email}?`,
                    label: 'Remove',
                    action: () => onRemoveMember(team.id, member.id),
                  })
                }
                disabled={busy}
              >
                Remove
              </button>
            )}
          </li>
        ))}
      </ul>
      {isOwner && (
        <form className="inline-form" onSubmit={handleAddMember} noValidate>
          <div className="field">
            <label htmlFor={`member-${team.id}`} className="label">Add a member</label>
            <input
              id={`member-${team.id}`}
              type="email"
              className="input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="person@example.com"
            />
          </div>
          <button type="submit" className="btn btn-primary" disabled={busy || !email.trim()}>
            Add
          </button>
        </form>
      )}
      <ErrorMessage message={error} />
      {confirming ? (
        <div className="actions confirm">
          <span className="confirm-text">{confirming.text}</span>
          <button type="button" className="btn btn-secondary" onClick={() => askToConfirm(null)} disabled={busy}>
            Cancel
          </button>
          <button type="button" className="btn btn-danger" onClick={() => run(confirming.action)} disabled={busy}>
            {busy ? 'Working…' : confirming.label}
          </button>
        </div>
      ) : (
        <div className="actions">
          {isOwner ? (
            <>
              <button type="button" className="btn btn-secondary" onClick={() => setRenaming(true)} disabled={busy}>
                Rename
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() =>
                  askToConfirm({ text: 'Delete this team?', label: 'Delete', action: () => onDelete(team.id) })
                }
                disabled={busy}
              >
                Delete
              </button>
            </>
          ) : (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() =>
                askToConfirm({ text: 'Leave this team?', label: 'Leave', action: () => onLeave(team.id, user.id) })
              }
              disabled={busy}
            >
              Leave
            </button>
          )}
        </div>
      )}
    </article>
  )
}
