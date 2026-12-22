import { useState } from 'react'
import ErrorMessage from './ErrorMessage.jsx'
import Modal from './Modal.jsx'

// Asks before a destructive action. `onConfirm` may throw; its error is shown and the
// modal stays open.
export default function ConfirmModal({ title, text, confirmLabel, onConfirm, onClose }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleConfirm() {
    setBusy(true)
    setError(null)
    try {
      await onConfirm()
      onClose()
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <Modal title={title} onClose={onClose}>
      <p>{text}</p>
      <ErrorMessage message={error} />
      <div className="actions">
        <button type="button" className="btn btn-secondary" onClick={onClose} disabled={busy} data-autofocus>
          Cancel
        </button>
        <button type="button" className="btn btn-danger" onClick={handleConfirm} disabled={busy}>
          {busy ? 'Working…' : confirmLabel}
        </button>
      </div>
    </Modal>
  )
}
