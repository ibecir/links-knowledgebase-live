import ErrorMessage from '../components/ErrorMessage.jsx'
import LinkCard from '../components/LinkCard.jsx'
import Spinner from '../components/Spinner.jsx'
import { useLinks } from '../hooks/useLinks.js'

export default function LinksPage() {
  const { links, loading, error, reload } = useLinks()

  return (
    <section>
      <h1 className="page-title">Your links</h1>
      {loading ? (
        <Spinner label="Loading your links…" />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : links.length === 0 ? (
        <div className="card empty">
          <p>No links yet.</p>
          <p className="muted">Links you save will show up here.</p>
        </div>
      ) : (
        <ul className="link-list">
          {links.map((link) => (
            <li key={link.id}>
              <LinkCard link={link} />
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
