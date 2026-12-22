import { useId, useState } from 'react'
import ErrorMessage from './ErrorMessage.jsx'

// A form with one required text field, e.g. a team's name or a member's email.
// `onSubmit` receives the trimmed value and may throw; its error message
// (e.g. a duplicate name) is shown above the buttons.
export default function TextForm({
  label,
  type = 'text',
  initialValue = '',
  placeholder,
  maxLength,
  submitLabel,
  onSubmit,
  onCancel,
}) {
  const id = useId()
  const [value, setValue] = useState(initialValue)
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setSaving(true)
    setError(null)
    try {
      await onSubmit(value.trim())
    } catch (err) {
      setError(err.message)
      setSaving(false)
    }
  }

  return (
    <form className="form" onSubmit={handleSubmit} noValidate>
      <div className="field">
        <label htmlFor={id} className="label">{label}</label>
        <input
          id={id}
          type={type}
          className="input"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder={placeholder}
          maxLength={maxLength}
          data-autofocus
          required
        />
      </div>
      <ErrorMessage message={error} />
      <div className="actions">
        <button type="button" className="btn btn-secondary" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
        <button type="submit" className="btn btn-primary" disabled={saving || !value.trim()}>
          {saving ? 'Saving…' : submitLabel}
        </button>
      </div>
    </form>
  )
}
