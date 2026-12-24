import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import LinkCard from '../components/LinkCard.jsx'
import LinkForm from '../components/LinkForm.jsx'
import LinkTabs from '../components/LinkTabs.jsx'
import Modal from '../components/Modal.jsx'
import Spinner from '../components/Spinner.jsx'
import { useLinks } from '../hooks/useLinks.js'

export default function LinksPage() {
  const { links, loading, error, reload, createLink, updateLink, deleteLink, ingestLink } = useLinks()
  const [adding, setAdding] = useState(false)

  async function handleCreate(data) {
    await createLink(data)
    setAdding(false)
  }

  return (
    <section>
      <div className="page-head">
        <h1 className="page-title">Links</h1>
        {!loading && !error && (
          <button type="button" className="btn btn-primary" onClick={() => setAdding(true)}>
            Add link
          </button>
        )}
      </div>
      <LinkTabs />

      {adding && (
        <Modal title="Add a link" onClose={() => setAdding(false)}>
          <LinkForm submitLabel="Save link" onSubmit={handleCreate} onCancel={() => setAdding(false)} />
        </Modal>
      )}

      {loading ? (
        <Spinner label="Loading your links…" />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : links.length === 0 ? (
        <div className="card empty">
          <p>No links yet.</p>
          <p className="muted">Use “Add link” to save your first one.</p>
        </div>
      ) : (
        <ul className="link-list">
          {links.map((link) => (
            <li key={link.id}>
              <LinkCard link={link} onUpdate={updateLink} onDelete={deleteLink} onIngest={ingestLink} />
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
