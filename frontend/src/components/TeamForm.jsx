import { useId, useState } from 'react'
import ErrorMessage from './ErrorMessage.jsx'

const NAME_MAX = 100

// Creates or renames a team. `onSubmit` receives the name and may throw;
// its error message (e.g. a duplicate name) is shown above the buttons.
export default function TeamForm({ initialName = '', submitLabel, onSubmit, onCancel }) {
  const id = useId()
  const [name, setName] = useState(initialName)
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setSaving(true)
    setError(null)
    try {
      await onSubmit(name.trim())
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  return (
    <form className="form link-form" onSubmit={handleSubmit} noValidate>
      <div className="field">
        <label htmlFor={id} className="label">Team name</label>
        <input
          id={id}
          className="input"
          value={name}
          onChange={(e) => setName(e.target.value)}
          maxLength={NAME_MAX}
          autoFocus
          required
        />
      </div>
      <ErrorMessage message={error} />
      <div className="actions">
        <button type="button" className="btn btn-secondary" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
        <button type="submit" className="btn btn-primary" disabled={saving || !name.trim()}>
          {saving ? 'Saving…' : submitLabel}
        </button>
      </div>
    </form>
  )
}
