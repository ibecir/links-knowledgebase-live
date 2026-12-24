import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import LinkTabs from '../components/LinkTabs.jsx'
import Spinner from '../components/Spinner.jsx'
import { askLinks } from '../services/api.js'

// Answers a question from the content of the user's own ingested links.
export default function AskPage() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null) // { answer, sources }
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult(await askLinks(question))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section>
      <div className="page-head">
        <h1 className="page-title">Links</h1>
      </div>
      <LinkTabs />

      <form className="ask-form" onSubmit={handleSubmit}>
        <input
          className="input"
          aria-label="Ask your links"
          placeholder="Ask your links a question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          maxLength={500}
        />
        <button type="submit" className="btn btn-primary" disabled={loading || !question.trim()}>
          Ask
        </button>
      </form>

      <ErrorMessage message={error} />
      {loading && <Spinner label="Reading your links…" />}
      {result && (
        <article className="card link-card">
          <p className="link-description">{result.answer}</p>
          {result.sources.length > 0 && (
            <>
              <h2 className="link-title">Sources</h2>
              {/* Numbered like the [1], [2] in the answer. */}
              <ol className="sources">
                {result.sources.map((link) => (
                  <li key={link.id}>
                    <a href={link.url} target="_blank" rel="noopener noreferrer">
                      {link.title || link.url}
                    </a>
                  </li>
                ))}
              </ol>
            </>
          )}
        </article>
      )}
    </section>
  )
}
