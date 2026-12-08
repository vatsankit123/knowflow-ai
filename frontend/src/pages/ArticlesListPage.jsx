// Article list (TASK-008 step 8; FR-025..FR-031, AC-011/014/015/016).
// Filters live in the URL so a filtered view can be shared/reloaded. Which
// articles are returned is decided by the backend per role; the status
// filter options below are only a convenience.
import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { articlesApi, categoriesApi } from '../api/endpoints'
import { canManageContent, isAdmin, useAuth } from '../auth/useAuth'
import { EmptyState, ErrorMessage, Spinner, StatusBadge, TagList } from '../components/Feedback'
import { useApiData } from '../hooks/useApiData'
import { formatDate, stripMarkdown } from '../utils/format'

const PAGE_SIZE = 10

export default function ArticlesListPage() {
  const { user } = useAuth()
  const [params, setParams] = useSearchParams()
  const search = params.get('search') || ''
  const categoryId = params.get('category_id') || ''
  const tag = params.get('tag') || ''
  const status = params.get('status') || ''
  const page = Math.max(1, Number(params.get('page')) || 1)

  const [searchText, setSearchText] = useState(search)
  const [tagText, setTagText] = useState(tag)

  const categories = useApiData(() => categoriesApi.list(), 'categories')
  const listKey = `${search}|${categoryId}|${tag}|${status}|${page}`
  const articles = useApiData(
    () =>
      articlesApi.list({
        page,
        page_size: PAGE_SIZE,
        search: search || undefined,
        category_id: categoryId || undefined,
        tag: tag || undefined,
        status: status || undefined,
      }),
    listKey,
  )

  const updateParams = (changes) => {
    const next = new URLSearchParams(params)
    for (const [key, value] of Object.entries(changes)) {
      if (value) next.set(key, value)
      else next.delete(key)
    }
    if (!('page' in changes)) next.delete('page')
    setParams(next)
  }

  const handleFilterSubmit = (event) => {
    event.preventDefault()
    updateParams({ search: searchText.trim(), tag: tagText.trim() })
  }

  const clearFilters = () => {
    setSearchText('')
    setTagText('')
    setParams(new URLSearchParams())
  }

  const canFilterStatus = canManageContent(user)
  const statusOptions = isAdmin(user)
    ? ['DRAFT', 'PUBLISHED', 'ARCHIVED']
    : ['DRAFT', 'PUBLISHED']
  const hasFilters = Boolean(search || categoryId || tag || status)
  const total = articles.data?.total ?? 0
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE))

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Articles</h1>
          <p className="muted">Browse and search the knowledge base.</p>
        </div>
        {canManageContent(user) && (
          <Link to="/articles/new" className="btn btn-primary">
            + Create article
          </Link>
        )}
      </div>

      <form className="card filters" onSubmit={handleFilterSubmit} role="search">
        <label className="field field-grow">
          <span>Search</span>
          <input
            type="search"
            value={searchText}
            onChange={(event) => setSearchText(event.target.value)}
            placeholder="Search titles and content…"
          />
        </label>
        <label className="field">
          <span>Category</span>
          <select
            value={categoryId}
            onChange={(event) => updateParams({ category_id: event.target.value })}
          >
            <option value="">All categories</option>
            {(categories.data || []).map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </label>
        <label className="field">
          <span>Tag</span>
          <input
            type="text"
            value={tagText}
            onChange={(event) => setTagText(event.target.value)}
            placeholder="e.g. setup"
          />
        </label>
        {canFilterStatus && (
          <label className="field">
            <span>Status</span>
            <select
              value={status}
              onChange={(event) => updateParams({ status: event.target.value })}
            >
              <option value="">Any status</option>
              {statusOptions.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </label>
        )}
        <div className="filter-actions">
          <button type="submit" className="btn btn-primary">
            Apply
          </button>
          {hasFilters && (
            <button type="button" className="btn btn-ghost" onClick={clearFilters}>
              Clear
            </button>
          )}
        </div>
      </form>

      {articles.loading && <Spinner label="Loading articles…" />}
      <ErrorMessage message={articles.error} onRetry={articles.reload} />

      {!articles.loading && !articles.error && articles.data && (
        <>
          {articles.data.items.length === 0 ? (
            <EmptyState title="No articles found">
              {hasFilters
                ? 'Try different search terms or clear the filters.'
                : 'There are no articles you can see yet.'}
            </EmptyState>
          ) : (
            <ul className="article-list">
              {articles.data.items.map((article) => (
                <li key={article.id} className="card article-card">
                  <div className="article-card-head">
                    <h2>
                      <Link to={`/articles/${article.id}`}>{article.title}</Link>
                    </h2>
                    <StatusBadge status={article.status} />
                  </div>
                  <p className="article-preview">{stripMarkdown(article.content_preview)}</p>
                  <div className="article-meta">
                    <span className="chip">{article.category.name}</span>
                    <TagList tags={article.tags} />
                    <span className="muted small meta-right">
                      {article.author.name} · {formatDate(article.updated_at)}
                    </span>
                  </div>
                </li>
              ))}
            </ul>
          )}

          <nav className="pagination" aria-label="Pagination">
            <button
              type="button"
              className="btn btn-small"
              disabled={page <= 1}
              onClick={() => updateParams({ page: String(page - 1) })}
            >
              ← Previous
            </button>
            <span className="muted small">
              Page {page} of {totalPages} · {total} article{total === 1 ? '' : 's'}
            </span>
            <button
              type="button"
              className="btn btn-small"
              disabled={page >= totalPages}
              onClick={() => updateParams({ page: String(page + 1) })}
            >
              Next →
            </button>
          </nav>
        </>
      )}
    </div>
  )
}
