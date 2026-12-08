// Create / edit article (TASK-008 step 9; FR-015..FR-021, AC-017/018/022).
// Validation here is only for fast feedback: the backend re-validates
// everything and its messages are shown inline.
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { getErrorMessage } from '../api/client'
import { articlesApi, categoriesApi } from '../api/endpoints'
import { ErrorMessage, Spinner } from '../components/Feedback'
import { useApiData } from '../hooks/useApiData'
import { parseTags } from '../utils/format'

const EMPTY_ARTICLE = {
  title: '',
  content: '',
  category: { id: '' },
  tags: [],
  status: 'DRAFT',
}

export default function ArticleFormPage() {
  const { id } = useParams()
  const isEdit = Boolean(id)

  const categories = useApiData(() => categoriesApi.list(), 'categories')
  const article = useApiData(
    () => (isEdit ? articlesApi.get(id) : Promise.resolve(EMPTY_ARTICLE)),
    `form-${id || 'new'}`,
  )

  if (categories.loading || article.loading) return <Spinner label="Loading form…" />
  const loadError = categories.error || article.error
  if (loadError) {
    return (
      <div className="card notice">
        <h1>Could not load the editor</h1>
        <ErrorMessage message={loadError} />
        <Link to="/articles" className="btn">
          ← Back to articles
        </Link>
      </div>
    )
  }

  if (isEdit && article.data.status === 'ARCHIVED') {
    return (
      <div className="card notice">
        <h1>Archived articles cannot be edited</h1>
        <Link to={`/articles/${id}`} className="btn">
          ← Back to article
        </Link>
      </div>
    )
  }

  return (
    <ArticleForm
      key={id || 'new'}
      articleId={id}
      initial={article.data}
      categories={categories.data}
    />
  )
}

function ArticleForm({ articleId, initial, categories }) {
  const navigate = useNavigate()
  const isEdit = Boolean(articleId)
  const isPublished = initial.status === 'PUBLISHED'

  const [title, setTitle] = useState(initial.title)
  const [content, setContent] = useState(initial.content)
  const [categoryId, setCategoryId] = useState(String(initial.category.id || ''))
  const [tagsText, setTagsText] = useState(initial.tags.join(', '))
  const [changeSummary, setChangeSummary] = useState('')
  const [fieldErrors, setFieldErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  // If creating succeeds but publishing fails, retrying must not create a duplicate.
  const [createdId, setCreatedId] = useState(null)

  const validate = () => {
    const errors = {}
    if (!title.trim()) errors.title = 'Title is required.'
    if (!categoryId) errors.category = 'Choose a category.'
    if (!content.trim()) errors.content = 'Content is required.'
    setFieldErrors(errors)
    return Object.keys(errors).length === 0
  }

  const save = async ({ publish }) => {
    setFormError('')
    if (!validate()) return
    setSubmitting(true)

    const body = {
      title: title.trim(),
      content: content.trim(),
      category_id: Number(categoryId),
      tags: parseTags(tagsText),
    }

    try {
      let targetId = articleId || createdId
      if (targetId) {
        await articlesApi.update(targetId, {
          ...body,
          change_summary: changeSummary.trim() || undefined,
        })
      } else {
        const created = await articlesApi.create(body)
        targetId = created.id
        setCreatedId(created.id)
      }
      if (publish) {
        await articlesApi.publish(targetId)
      }
      navigate(`/articles/${targetId}`, { replace: true })
    } catch (err) {
      setFormError(getErrorMessage(err))
      setSubmitting(false)
    }
  }

  const cancelTarget = articleId ? `/articles/${articleId}` : '/articles'

  return (
    <div>
      <div className="breadcrumbs">
        <Link to={cancelTarget}>← Cancel</Link>
      </div>
      <div className="page-header">
        <h1>{isEdit ? 'Edit article' : 'Create article'}</h1>
      </div>

      <form
        className="card form"
        noValidate
        onSubmit={(event) => {
          event.preventDefault()
          save({ publish: false })
        }}
      >
        <ErrorMessage message={formError} />

        <label className="field">
          <span>Title</span>
          <input
            type="text"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            aria-invalid={Boolean(fieldErrors.title)}
            maxLength={200}
          />
          {fieldErrors.title && <small className="field-error">{fieldErrors.title}</small>}
        </label>

        <div className="form-row">
          <label className="field">
            <span>Category</span>
            <select
              value={categoryId}
              onChange={(event) => setCategoryId(event.target.value)}
              aria-invalid={Boolean(fieldErrors.category)}
            >
              <option value="">Select a category…</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
            {fieldErrors.category && <small className="field-error">{fieldErrors.category}</small>}
          </label>

          <label className="field">
            <span>Tags</span>
            <input
              type="text"
              value={tagsText}
              onChange={(event) => setTagsText(event.target.value)}
              placeholder="comma, separated, tags"
            />
          </label>
        </div>

        <label className="field">
          <span>Content</span>
          <textarea
            rows={16}
            value={content}
            onChange={(event) => setContent(event.target.value)}
            aria-invalid={Boolean(fieldErrors.content)}
            placeholder="Plain text or simple markdown (## headings, - lists, `code`)."
          />
          {fieldErrors.content && <small className="field-error">{fieldErrors.content}</small>}
        </label>

        {isEdit && (
          <label className="field">
            <span>Change summary (optional)</span>
            <input
              type="text"
              value={changeSummary}
              onChange={(event) => setChangeSummary(event.target.value)}
              placeholder="What changed and why? Saved in version history."
              maxLength={300}
            />
          </label>
        )}

        <div className="form-actions">
          <button type="submit" className="btn" disabled={submitting}>
            {isPublished ? 'Save changes' : 'Save draft'}
          </button>
          {!isPublished && (
            <button
              type="button"
              className="btn btn-primary"
              disabled={submitting}
              onClick={() => save({ publish: true })}
            >
              {submitting ? 'Saving…' : 'Publish'}
            </button>
          )}
          <Link to={cancelTarget} className="btn btn-ghost">
            Cancel
          </Link>
        </div>
      </form>
    </div>
  )
}
