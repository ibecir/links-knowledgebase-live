import { useState } from 'react'
import ErrorMessage from './ErrorMessage.jsx'
import LinkForm from './LinkForm.jsx'
import StatusBadge from './StatusBadge.jsx'

export default function LinkCard({ link, onUpdate, onDelete }) {
  const [mode, setMode] = useState('view') // view | edit | confirm-delete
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
      <ErrorMessage message={error} />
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
        <div className="actions">
          <button type="button" className="btn btn-secondary" onClick={() => setMode('edit')}>
            Edit
          </button>
          <button type="button" className="btn btn-secondary" onClick={() => setMode('confirm-delete')}>
            Delete
          </button>
        </div>
      )}
    </article>
  )
}
