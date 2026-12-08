// Article detail (TASK-008 step 10; AC-012/013/017..019/021).
// Action buttons are shown per role as a convenience. A restricted or
// missing article produces the backend's 404, shown as "not found"
// (ADR-002); the UI never tries to distinguish the two.
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { getErrorMessage } from '../api/client'
import { articlesApi } from '../api/endpoints'
import { canManageContent, isAdmin, useAuth } from '../auth/useAuth'
import { ErrorMessage, Spinner, StatusBadge, TagList } from '../components/Feedback'
import MarkdownLite from '../components/MarkdownLite'
import { useApiData } from '../hooks/useApiData'
import { formatDate } from '../utils/format'

export default function ArticleDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { user } = useAuth()
  const article = useApiData(() => articlesApi.get(id), `article-${id}`)
  const [actionError, setActionError] = useState('')
  const [busy, setBusy] = useState(false)

  const runAction = async (action, { confirmText, onDone } = {}) => {
    if (confirmText && !window.confirm(confirmText)) return
    setActionError('')
    setBusy(true)
    try {
      await action()
      if (onDone) onDone()
      else article.reload()
    } catch (err) {
      setActionError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }

  if (article.loading) return <Spinner label="Loading article…" />

  if (article.error) {
    return (
      <div className="card notice">
        <h1>Article not found</h1>
        <p className="muted">{article.error}</p>
        <Link to="/articles" className="btn">
          ← Back to articles
        </Link>
      </div>
    )
  }

  const item = article.data
  const manage = canManageContent(user)
  const isDraft = item.status === 'DRAFT'
  const isPublished = item.status === 'PUBLISHED'
  const isArchived = item.status === 'ARCHIVED'

  return (
    <article className="article-detail">
      <div className="breadcrumbs">
        <Link to="/articles">← Back to articles</Link>
      </div>

      <div className="card">
        <header className="detail-head">
          <div>
            <div className="detail-title-row">
              <h1>{item.title}</h1>
              <StatusBadge status={item.status} />
            </div>
            <div className="article-meta">
              <span className="chip">{item.category.name}</span>
              <TagList tags={item.tags} />
            </div>
          </div>

          <div className="action-row">
            {manage && !isArchived && (
              <Link to={`/articles/${item.id}/edit`} className="btn">
                Edit
              </Link>
            )}
            {manage && (
              <Link to={`/articles/${item.id}/versions`} className="btn">
                Version history
              </Link>
            )}
            {manage && isDraft && (
              <button
                type="button"
                className="btn btn-primary"
                disabled={busy}
                onClick={() => runAction(() => articlesApi.publish(item.id))}
              >
                Publish
              </button>
            )}
            {isAdmin(user) && isPublished && (
              <button
                type="button"
                className="btn btn-warning"
                disabled={busy}
                onClick={() =>
                  runAction(() => articlesApi.archive(item.id), {
                    confirmText:
                      'Archive this article? Viewers and the Knowledge Agent will no longer be able to access it.',
                  })
                }
              >
                Archive
              </button>
            )}
            {isAdmin(user) && (
              <button
                type="button"
                className="btn btn-danger"
                disabled={busy}
                onClick={() =>
                  runAction(() => articlesApi.remove(item.id), {
                    confirmText: 'Delete this article? It will be hidden from everyone.',
                    onDone: () => navigate('/articles', { replace: true }),
                  })
                }
              >
                Delete
              </button>
            )}
          </div>
        </header>

        <ErrorMessage message={actionError} />

        <dl className="meta-grid">
          <div>
            <dt>Author</dt>
            <dd>{item.author.name}</dd>
          </div>
          <div>
            <dt>Version</dt>
            <dd>v{item.version_number}</dd>
          </div>
          <div>
            <dt>Last updated</dt>
            <dd>{formatDate(item.updated_at)}</dd>
          </div>
          {item.published_at && (
            <div>
              <dt>Published</dt>
              <dd>{formatDate(item.published_at)}</dd>
            </div>
          )}
          {item.archived_at && (
            <div>
              <dt>Archived</dt>
              <dd>{formatDate(item.archived_at)}</dd>
            </div>
          )}
        </dl>

        <MarkdownLite text={item.content} />
      </div>
    </article>
  )
}
