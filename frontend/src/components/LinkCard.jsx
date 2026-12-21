import StatusBadge from './StatusBadge.jsx'

export default function LinkCard({ link }) {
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
    </article>
  )
}
