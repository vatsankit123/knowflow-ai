// Ask AI (TASK-008 step 13; FR-038..FR-043, AC-025/028/029).
// Everything shown comes from the backend response: the answer text
// (including the exact no-information message), the grounded flag and the
// sources. The UI never composes or invents an answer (AI-009).
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { getErrorMessage } from '../api/client'
import { agentApi } from '../api/endpoints'
import { ErrorMessage, Spinner } from '../components/Feedback'
import MarkdownLite from '../components/MarkdownLite'
import { formatScore } from '../utils/format'

export default function AskAiPage() {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)

  const handleSubmit = async (event) => {
    event.preventDefault()
    const trimmed = question.trim()
    if (!trimmed) {
      setError('Please type a question first.')
      return
    }
    setError('')
    setResult(null)
    setLoading(true)
    try {
      setResult(await agentApi.ask(trimmed))
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Ask the Knowledge Agent</h1>
          <p className="muted">
            Answers come only from published articles you can access, and always cite their source.
          </p>
        </div>
      </div>

      <form className="card form" onSubmit={handleSubmit} noValidate>
        <label className="field">
          <span>Your question</span>
          <textarea
            rows={3}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="e.g. How do I set up my local development environment?"
            onKeyDown={(event) => {
              if (event.key === 'Enter' && (event.metaKey || event.ctrlKey)) handleSubmit(event)
            }}
          />
        </label>
        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Searching…' : 'Ask'}
          </button>
          <span className="muted small">Tip: Ctrl/⌘ + Enter to send</span>
        </div>
      </form>

      <ErrorMessage message={error} />
      {loading && <Spinner label="Searching the knowledge base…" />}

      {result && (
        <section className="answer" aria-live="polite">
          <div className={`card answer-card ${result.grounded ? 'is-grounded' : 'is-ungrounded'}`}>
            <div className="answer-head">
              <h2>Answer</h2>
              <span className={`badge ${result.grounded ? 'badge-grounded' : 'badge-ungrounded'}`}>
                {result.grounded ? '✓ Grounded in published articles' : 'No supporting article found'}
              </span>
            </div>
            <div className="answer-text">
              <MarkdownLite text={result.answer} />
            </div>
          </div>

          {result.grounded && result.sources.length > 0 && (
            <>
              <h2 className="section-title">Sources</h2>
              <ul className="source-list">
                {result.sources.map((source) => (
                  <li key={source.article_id} className="card source-card">
                    <div className="source-head">
                      <h3>{source.title}</h3>
                      <span className="chip">{formatScore(source.relevance_score)}</span>
                    </div>
                    <div className="source-excerpt">
                      <MarkdownLite text={source.excerpt} />
                    </div>
                    <Link to={`/articles/${source.article_id}`} className="btn btn-small">
                      View full article →
                    </Link>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}
    </div>
  )
}
