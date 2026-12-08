// Category management (TASK-008 step 12; FR-009..FR-014, AC-004/005/006).
// Reachable by ADMIN only in the UI; the backend independently rejects
// non-admin create/update/deactivate calls with 403.
import { useState } from 'react'
import { getErrorMessage } from '../api/client'
import { categoriesApi } from '../api/endpoints'
import { EmptyState, ErrorMessage, Spinner } from '../components/Feedback'
import { useApiData } from '../hooks/useApiData'
import { formatDate } from '../utils/format'

export default function CategoriesPage() {
  const categories = useApiData(() => categoriesApi.list(), 'categories-admin')
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [createError, setCreateError] = useState('')
  const [actionError, setActionError] = useState('')
  const [editing, setEditing] = useState(null) // { id, name, description }
  const [busy, setBusy] = useState(false)

  const run = async (action, onError) => {
    setBusy(true)
    try {
      await action()
      categories.reload()
      return true
    } catch (err) {
      onError(getErrorMessage(err))
      return false
    } finally {
      setBusy(false)
    }
  }

  const handleCreate = async (event) => {
    event.preventDefault()
    setCreateError('')
    if (!name.trim()) {
      setCreateError('Category name is required.')
      return
    }
    const ok = await run(
      () =>
        categoriesApi.create({
          name: name.trim(),
          description: description.trim() || undefined,
        }),
      setCreateError,
    )
    if (ok) {
      setName('')
      setDescription('')
    }
  }

  const handleSaveEdit = async (event) => {
    event.preventDefault()
    setActionError('')
    if (!editing.name.trim()) {
      setActionError('Category name is required.')
      return
    }
    const ok = await run(
      () =>
        categoriesApi.update(editing.id, {
          name: editing.name.trim(),
          description: editing.description.trim() || null,
        }),
      setActionError,
    )
    if (ok) setEditing(null)
  }

  const handleDeactivate = async (category) => {
    if (
      !window.confirm(
        `Deactivate "${category.name}"? It will no longer be selectable for new articles.`,
      )
    ) {
      return
    }
    setActionError('')
    await run(() => categoriesApi.deactivate(category.id), setActionError)
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Categories</h1>
          <p className="muted">Organise articles. Only administrators can change categories.</p>
        </div>
      </div>

      <form className="card form-inline" onSubmit={handleCreate} noValidate>
        <h2>New category</h2>
        <ErrorMessage message={createError} />
        <div className="form-row">
          <label className="field">
            <span>Name</span>
            <input
              type="text"
              value={name}
              onChange={(event) => setName(event.target.value)}
              maxLength={100}
            />
          </label>
          <label className="field field-grow">
            <span>Description (optional)</span>
            <input
              type="text"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
          </label>
          <div className="field field-button">
            <button type="submit" className="btn btn-primary" disabled={busy}>
              Add category
            </button>
          </div>
        </div>
      </form>

      <ErrorMessage message={actionError} />
      {categories.loading && <Spinner label="Loading categories…" />}
      <ErrorMessage message={categories.error} onRetry={categories.reload} />

      {categories.data && categories.data.length === 0 && (
        <EmptyState title="No active categories">Create one above to get started.</EmptyState>
      )}

      {categories.data && categories.data.length > 0 && (
        <div className="card table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Description</th>
                <th>Updated</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {categories.data.map((category) =>
                editing?.id === category.id ? (
                  <tr key={category.id} className="row-selected">
                    <td colSpan={4}>
                      <form className="form-row inline-edit" onSubmit={handleSaveEdit} noValidate>
                        <label className="field">
                          <span>Name</span>
                          <input
                            type="text"
                            value={editing.name}
                            onChange={(event) => setEditing({ ...editing, name: event.target.value })}
                          />
                        </label>
                        <label className="field field-grow">
                          <span>Description</span>
                          <input
                            type="text"
                            value={editing.description}
                            onChange={(event) =>
                              setEditing({ ...editing, description: event.target.value })
                            }
                          />
                        </label>
                        <div className="field field-button">
                          <button type="submit" className="btn btn-primary btn-small" disabled={busy}>
                            Save
                          </button>
                          <button
                            type="button"
                            className="btn btn-ghost btn-small"
                            onClick={() => setEditing(null)}
                          >
                            Cancel
                          </button>
                        </div>
                      </form>
                    </td>
                  </tr>
                ) : (
                  <tr key={category.id}>
                    <td>
                      <strong>{category.name}</strong>
                    </td>
                    <td>{category.description || <span className="muted">—</span>}</td>
                    <td>{formatDate(category.updated_at)}</td>
                    <td className="row-actions">
                      <button
                        type="button"
                        className="btn btn-small"
                        onClick={() =>
                          setEditing({
                            id: category.id,
                            name: category.name,
                            description: category.description || '',
                          })
                        }
                      >
                        Edit
                      </button>
                      <button
                        type="button"
                        className="btn btn-small btn-danger"
                        disabled={busy}
                        onClick={() => handleDeactivate(category)}
                      >
                        Deactivate
                      </button>
                    </td>
                  </tr>
                ),
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
