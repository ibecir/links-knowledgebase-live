import ErrorMessage from '../components/ErrorMessage.jsx'
import LinkCard from '../components/LinkCard.jsx'
import LinkTabs from '../components/LinkTabs.jsx'
import Spinner from '../components/Spinner.jsx'
import { useSharedLinks } from '../hooks/useSharedLinks.js'

export default function SharedLinksPage() {
  const { links, loading, error, reload, updateLink } = useSharedLinks()

  return (
    <section>
      <div className="page-head">
        <h1 className="page-title">Links</h1>
      </div>
      <LinkTabs />

      {loading ? (
        <Spinner label="Loading shared links…" />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : links.length === 0 ? (
        <div className="card empty">
          <p>Nothing shared with you yet.</p>
          <p className="muted">Links that people share with you or your teams appear here.</p>
        </div>
      ) : (
        <ul className="link-list">
          {links.map((link) => (
            <li key={link.id}>
              <LinkCard link={link} onUpdate={updateLink} />
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
