import { useState } from 'react'
import ErrorMessage from './ErrorMessage.jsx'

const TITLE_MAX = 255
const DESCRIPTION_MAX = 2000

function validate({ url, title, description }) {
  const errors = {}
  const trimmed = url.trim()
  if (!trimmed) {
    errors.url = 'URL is required.'
  } else {
    let parsed = null
    try {
      parsed = new URL(trimmed)
    } catch {
      // handled below
    }
    if (!parsed || !['http:', 'https:'].includes(parsed.protocol)) {
      errors.url = 'Enter a full URL starting with http:// or https://'
    }
  }
  if (title.trim().length > TITLE_MAX) errors.title = `Title must be at most ${TITLE_MAX} characters.`
  if (description.trim().length > DESCRIPTION_MAX) {
    errors.description = `Notes must be at most ${DESCRIPTION_MAX} characters.`
  }
  return errors
}

// Create and edit form. `onSubmit` receives {url, title, description} and may throw;
// its error message (e.g. a duplicate URL) is shown above the buttons.
export default function LinkForm({ initial, submitLabel, onSubmit, onCancel }) {
  const [values, setValues] = useState({
    url: initial?.url ?? '',
    title: initial?.title ?? '',
    description: initial?.description ?? '',
  })
  const [errors, setErrors] = useState({})
  const [serverError, setServerError] = useState(null)
  const [saving, setSaving] = useState(false)

  function handleChange(event) {
    const { name, value } = event.target
    setValues((v) => ({ ...v, [name]: value }))
    if (errors[name]) setErrors((e) => ({ ...e, [name]: undefined }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const found = validate(values)
    setErrors(found)
    setServerError(null)
    if (Object.keys(found).length > 0) return

    setSaving(true)
    try {
      // Empty title/description are sent as "" and stored as null by the API.
      await onSubmit({ url: values.url.trim(), title: values.title, description: values.description })
    } catch (err) {
      setServerError(err.message)
      setSaving(false)
    }
  }

  const id = initial?.id ?? 'new'

  return (
    <form className="form link-form" onSubmit={handleSubmit} noValidate>
      <div className="field">
        <label htmlFor={`url-${id}`} className="label">URL</label>
        <input
          id={`url-${id}`}
          name="url"
          type="url"
          className={`input${errors.url ? ' input-invalid' : ''}`}
          value={values.url}
          onChange={handleChange}
          placeholder="https://example.com/article"
          aria-invalid={Boolean(errors.url)}
          autoFocus
          required
        />
        {errors.url && <span className="field-error">{errors.url}</span>}
      </div>
      <div className="field">
        <label htmlFor={`title-${id}`} className="label">
          Title <span className="muted">(optional)</span>
        </label>
        <input
          id={`title-${id}`}
          name="title"
          className={`input${errors.title ? ' input-invalid' : ''}`}
          value={values.title}
          onChange={handleChange}
          aria-invalid={Boolean(errors.title)}
        />
        {errors.title && <span className="field-error">{errors.title}</span>}
      </div>
      <div className="field">
        <label htmlFor={`description-${id}`} className="label">
          Notes <span className="muted">(optional)</span>
        </label>
        <textarea
          id={`description-${id}`}
          name="description"
          rows={3}
          className={`input${errors.description ? ' input-invalid' : ''}`}
          value={values.description}
          onChange={handleChange}
          aria-invalid={Boolean(errors.description)}
        />
        {errors.description && <span className="field-error">{errors.description}</span>}
      </div>
      <ErrorMessage message={serverError} />
      <div className="actions">
        <button type="button" className="btn btn-secondary" onClick={onCancel} disabled={saving}>
          Cancel
        </button>
        <button type="submit" className="btn btn-primary" disabled={saving}>
          {saving ? 'Saving…' : submitLabel}
        </button>
      </div>
    </form>
  )
}
