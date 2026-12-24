import { useState } from 'react'
import ErrorMessage from '../components/ErrorMessage.jsx'
import Spinner from '../components/Spinner.jsx'
import { askQuestion } from '../services/api.js'

const QUESTION_MAX = 500

// One question at a time, answered from the content of the user's own links.
export default function QuestionsPage() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null) // { question, answer, sources }
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function handleSubmit(event) {
    event.preventDefault()
    const asked = question.trim()
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      setResult({ question: asked, ...(await askQuestion(asked)) })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section>
      <div className="page-head">
        <h1 className="page-title">Questions</h1>
      </div>

      <form className="form question-form" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="question" className="label">Ask about the content of your links</label>
          <input
            id="question"
            className="input"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            maxLength={QUESTION_MAX}
            autoComplete="off"
            required
          />
        </div>
        <div className="actions">
          <button type="submit" className="btn btn-primary" disabled={loading || !question.trim()}>
            {loading ? 'Asking…' : 'Ask'}
          </button>
        </div>
      </form>

      <ErrorMessage message={error} />
      {loading && <Spinner label="Searching your links…" />}
      {result && (
        <article className="card answer">
          <h2 className="link-title">{result.question}</h2>
          <p className="answer-text">{result.answer}</p>
          {result.sources.length > 0 && (
            <div className="answer-sources">
              <h3 className="label">Sources</h3>
              <ul className="row-list">
                {result.sources.map((source) => (
                  <li key={source.id} className="row">
                    <a className="row-name" href={source.url} target="_blank" rel="noopener noreferrer">
                      {source.title || source.url}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </article>
      )}
    </section>
  )
}
