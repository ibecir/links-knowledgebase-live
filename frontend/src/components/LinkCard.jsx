import { useState } from 'react'
import ErrorMessage from './ErrorMessage.jsx'
import LinkForm from './LinkForm.jsx'
import SharePanel from './SharePanel.jsx'
import StatusBadge from './StatusBadge.jsx'

// How a shared link reached the user, e.g. "directly and via Research, Design".
function sharedVia({ shared_directly: directly, teams }) {
  const via = teams.length > 0 ? `via ${teams.join(', ')}` : ''
  if (!via) return ''
  return directly ? ` directly and ${via}` : ` ${via}`
}

// One of the user's own links, or a link shared with them (it then has an owner_email
// and a permission). Only owners share and delete.
export default function LinkCard({ link, onUpdate, onDelete }) {
  const isOwner = link.owner_email === undefined
  const canEdit = isOwner || link.permission === 'edit'
  const [mode, setMode] = useState('view') // view | edit | share | confirm-delete
  const [deleting, setDeleting] = useState(false)
  const [error, setError] = useState(null)

  async function handleSave(data) {
    await onUpdate(link.id, data)
    setMode('view')
  }

  async function handleDelete() {
    setDeleting(true)
    setError(null)
    try {
      await onDelete(link.id) // on success the card is removed from the list
    } catch (err) {
      setError(err.message)
      setDeleting(false)
    }
  }

  if (mode === 'edit') {
    return (
      <article className="card link-card">
        <h2 className="link-title">Edit link</h2>
        <LinkForm initial={link} submitLabel="Save" onSubmit={handleSave} onCancel={() => setMode('view')} />
      </article>
    )
  }

  const anchor = (
    <a className="link-url" href={link.url} target="_blank" rel="noopener noreferrer">
      {link.url}
    </a>
  )

  return (
    <article className="card link-card">
      <div className="link-card-head">
        {/* Without a title, the URL itself is the heading (shown once, not twice). */}
        <h2 className="link-title">{link.title || anchor}</h2>
        <StatusBadge status={link.status} />
      </div>
      {link.title && anchor}
      {link.description && <p className="link-description">{link.description}</p>}
      <time className="link-date" dateTime={link.created_at}>
        Saved {new Date(link.created_at).toLocaleDateString()}
      </time>
      {!isOwner && (
        <p className="link-shared">
          Shared by {link.owner_email}
          {sharedVia(link)} · {canEdit ? 'Can edit' : 'Can view'}
        </p>
      )}
      <ErrorMessage message={error} />
      {mode === 'share' && <SharePanel linkId={link.id} onClose={() => setMode('view')} />}
      {mode === 'confirm-delete' ? (
        <div className="actions confirm">
          <span className="confirm-text">Delete this link?</span>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => {
              setMode('view')
              setError(null)
            }}
            disabled={deleting}
          >
            Cancel
          </button>
          <button type="button" className="btn btn-danger" onClick={handleDelete} disabled={deleting}>
            {deleting ? 'Deleting…' : 'Delete'}
          </button>
        </div>
      ) : (
        mode === 'view' &&
        canEdit && (
          <div className="actions">
            {isOwner && (
              <button type="button" className="btn btn-secondary" onClick={() => setMode('share')}>
                Share
              </button>
            )}
            <button type="button" className="btn btn-secondary" onClick={() => setMode('edit')}>
              Edit
            </button>
            {isOwner && (
              <button type="button" className="btn btn-secondary" onClick={() => setMode('confirm-delete')}>
                Delete
              </button>
            )}
          </div>
        )
      )}
    </article>
  )
}
