import { useState } from 'react'
import ConfirmModal from './ConfirmModal.jsx'
import ErrorMessage from './ErrorMessage.jsx'
import LinkForm from './LinkForm.jsx'
import Modal from './Modal.jsx'
import ShareModal from './ShareModal.jsx'
import StatusBadge from './StatusBadge.jsx'

// How a shared link reached the user, e.g. "directly and via Research, Design".
function sharedVia({ shared_directly: directly, teams }) {
  const via = teams.length > 0 ? `via ${teams.join(', ')}` : ''
  if (!via) return ''
  return directly ? ` directly and ${via}` : ` ${via}`
}

// One of the user's own links, or a link shared with them (it then has an owner_email
// and a permission). Only owners ingest, share and delete.
export default function LinkCard({ link, onUpdate, onDelete, onIngest }) {
  const isOwner = link.owner_email === undefined
  const canEdit = isOwner || link.permission === 'edit'
  const [modal, setModal] = useState(null) // null | edit | share | delete
  const [ingesting, setIngesting] = useState(false)
  const [ingestError, setIngestError] = useState(null)
  const close = () => setModal(null)
  const name = link.title || link.url

  async function handleSave(data) {
    await onUpdate(link.id, data)
    close()
  }

  async function handleIngest() {
    setIngesting(true)
    setIngestError(null)
    try {
      await onIngest(link.id)
    } catch (err) {
      setIngestError(err.message)
    } finally {
      setIngesting(false)
    }
  }

  const anchor = (
    <a className="link-url" href={link.url} target="_blank" rel="noopener noreferrer">
      {link.url}
    </a>
  )

  return (
    <>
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
        {link.health === 'broken' && (
          <p className="link-health">
            <span className="badge badge-failed">Broken</span>
            <span>
              {link.health_detail} · checked {new Date(link.health_checked_at).toLocaleDateString()}
            </span>
          </p>
        )}
        {!isOwner && (
          <p className="link-shared">
            Shared by {link.owner_email}
            {sharedVia(link)} · {canEdit ? 'Can edit' : 'Can view'}
          </p>
        )}
        <ErrorMessage message={ingestError} />
        {canEdit && (
          <div className="actions">
            {isOwner && (
              <button type="button" className="btn btn-secondary" onClick={handleIngest} disabled={ingesting}>
                {ingesting ? 'Ingesting…' : link.status === 'ingested' ? 'Re-ingest' : 'Ingest'}
              </button>
            )}
            {isOwner && (
              <button type="button" className="btn btn-secondary" onClick={() => setModal('share')}>
                Share
              </button>
            )}
            <button type="button" className="btn btn-secondary" onClick={() => setModal('edit')}>
              Edit
            </button>
            {isOwner && (
              <button type="button" className="btn btn-secondary" onClick={() => setModal('delete')}>
                Delete
              </button>
            )}
          </div>
        )}
      </article>
      {modal === 'share' && <ShareModal linkId={link.id} linkName={name} onClose={close} />}
      {modal === 'edit' && (
        <Modal title="Edit link" onClose={close}>
          <LinkForm initial={link} submitLabel="Save" onSubmit={handleSave} onCancel={close} />
        </Modal>
      )}
      {modal === 'delete' && (
        <ConfirmModal
          title="Delete this link?"
          text={`“${name}” will be deleted for you and for everyone it is shared with.`}
          confirmLabel="Delete"
          onConfirm={() => onDelete(link.id)}
          onClose={close}
        />
      )}
    </>
  )
}
