// Version history (TASK-008 step 11; FR-033..FR-036, AC-022/024).
// Lists versions newest-first and shows a read-only snapshot on demand.
// No diff UI (out of scope).
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { versionsApi } from '../api/endpoints'
import { EmptyState, ErrorMessage, Spinner, StatusBadge, TagList } from '../components/Feedback'
import MarkdownLite from '../components/MarkdownLite'
import { useApiData } from '../hooks/useApiData'
import { formatDate } from '../utils/format'

export default function ArticleVersionsPage() {
  const { id } = useParams()
  const [selected, setSelected] = useState(null)
  const versions = useApiData(() => versionsApi.list(id), `versions-${id}`)

  const snapshot = useApiData(
    () => (selected ? versionsApi.get(id, selected) : Promise.resolve(null)),
    `snapshot-${id}-${selected}`,
  )

  return (
    <div>
      <div className="breadcrumbs">
        <Link to={`/articles/${id}`}>← Back to article</Link>
      </div>
      <div className="page-header">
        <div>
          <h1>Version history</h1>
          <p className="muted">
            Each edit, publish or archive stores the previous state as a version.
          </p>
        </div>
      </div>

      {versions.loading && <Spinner label="Loading versions…" />}
      <ErrorMessage message={versions.error} onRetry={versions.reload} />

      {versions.data && versions.data.length === 0 && (
        <EmptyState title="No previous versions">
          This article has not been edited, published or archived yet.
        </EmptyState>
      )}

      {versions.data && versions.data.length > 0 && (
        <div className="card table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Version</th>
                <th>Previous title</th>
                <th>Previous status</th>
                <th>Changed by</th>
                <th>Date</th>
                <th>Summary</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {versions.data.map((version) => (
                <tr
                  key={version.id}
                  className={selected === version.version_number ? 'row-selected' : undefined}
                >
                  <td>v{version.version_number}</td>
                  <td>{version.title_snapshot}</td>
                  <td>
                    <StatusBadge status={version.status_snapshot} />
                  </td>
                  <td>User #{version.changed_by}</td>
                  <td>{formatDate(version.created_at)}</td>
                  <td>{version.change_summary || <span className="muted">—</span>}</td>
                  <td>
                    <button
                      type="button"
                      className="btn btn-small"
                      onClick={() =>
                        setSelected(selected === version.version_number ? null : version.version_number)
                      }
                    >
                      {selected === version.version_number ? 'Hide' : 'View snapshot'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selected && (
        <section className="card snapshot" aria-label={`Snapshot of version ${selected}`}>
          <h2>Snapshot of v{selected}</h2>
          {snapshot.loading && <Spinner label="Loading snapshot…" />}
          <ErrorMessage message={snapshot.error} onRetry={snapshot.reload} />
          {snapshot.data && (
            <>
              <div className="detail-title-row">
                <h3>{snapshot.data.title_snapshot}</h3>
                <StatusBadge status={snapshot.data.status_snapshot} />
              </div>
              <TagList tags={snapshot.data.tags_snapshot} />
              <MarkdownLite text={snapshot.data.content_snapshot} />
            </>
          )}
        </section>
      )}
    </div>
  )
}
