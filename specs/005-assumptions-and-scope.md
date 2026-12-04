# 005 — Assumptions and Scope

Status: Draft — pending human approval
Related: [001-project-intent.md](./001-project-intent.md),
[002-functional-requirements.md](./002-functional-requirements.md)

## Assumptions

1. **Local JWT auth is acceptable for the hackathon.** Production use would
   require an enterprise identity provider (e.g., Microsoft Entra ID); this
   is documented as a future improvement, not implemented now.
2. **Browser token storage.** The frontend may store the JWT access token
   in `localStorage` for simplicity. This is a known trade-off; production
   should use secure HTTP-only cookies. Recorded as ADR-004 in the design
   phase.
3. **Editor can view all drafts.** For the hackathon, EDITOR visibility
   includes all DRAFT articles (not only their own), to keep authorization
   rules simple or demo. This is an explicit scope decision, not an
   oversight.
4. **Direct restricted-article access returns 404, not 403.** When a VIEWER
   requests a DRAFT or ARCHIVED article by ID, the API returns HTTP 404 so
   that the existence of restricted internal content is not confirmed. This
   is recorded as ADR-002 in the design phase.
5. **TF-IDF retrieval is the default and only required AI backend.**
   Sentence-Transformers/FAISS/Chroma/vector-DB/LLM integrations are
   optional, disabled-by-default, environment-gated extensions, not part of
   the required deliverable.
6. **Rebuilding the retrieval index per request is acceptable.** Given the
   small demo dataset, the retrieval service may rebuild its TF-IDF index
   from the database before each question (or on each mutating article
   event) rather than maintaining an incrementally updated index. This does
   not scale to large datasets and is documented as a known limitation.
7. **SQLite is a single local file** under `backend/data/`, with no
   external database server. Alembic migrations are optional and may be
   omitted if they slow delivery; `create_all` plus an idempotent seed
   script is sufficient for a hackathon.
8. **Demo credentials are not production-safe.** The three seeded demo
   accounts and passwords are explicitly for local demonstration only and
   must not be reused in a production deployment.
9. **No rich-text editing.** Article content is plain text (optionally with
   simple markdown-style headings), not a WYSIWYG/rich-text document.
10. **No document ingestion.** Articles are authored directly in the
    application; there is no upload/ingestion pipeline for external files
    (PDF, Word, etc.).
11. **Single Knowledge Agent workflow.** The AI feature is one grounded
    retrieval-and-answer workflow, not a multi-agent orchestration system,
    and must be described accurately as such in all documentation.
12. **Two-day effort is a planning constraint**, used to bound scope choices
    (e.g., deferring version restoration, rich UI polish, and advanced
    analytics), not a literal time-tracking requirement.

## In-Scope (Summary)

- Three roles (ADMIN, EDITOR, VIEWER) with backend-enforced permissions.
- Article lifecycle: DRAFT → PUBLISHED → ARCHIVED, plus soft deletion.
- Category management (ADMIN-only mutation, logical deactivation).
- Tagging with normalized tag names.
- Version history with transactional snapshots on edit.
- Search, filtering, and pagination over articles, scoped by role.
- A local, provider-independent Knowledge Agent using TF-IDF + cosine
  similarity, with a configurable relevance threshold and a strict
  no-answer fallback.
- Optional, disabled-by-default LLM augmentation via environment
  configuration only.
- React + Vite frontend covering login, article CRUD/list/detail, version
  history, category management, and an Ask-AI page.
- Automated backend tests (Pytest) against an isolated test database.
- Full specification-first agentic development artifacts (specs, design,
  ADRs, AGENTS.md/CLAUDE.md, reusable commands/skills, validation scripts,
  evidence logs).

## Out-of-Scope (Carried Forward from Intent, Elaborated)

- Microservices, Kubernetes, message queues, event streaming, service mesh,
  multiple databases, complex cloud deployment.
- Full enterprise identity-provider integration (Entra ID or similar) —
  documented as a future improvement only.
- Rich-text/WYSIWYG editing; document ingestion; email notifications.
- Advanced analytics/usage dashboards.
- Version restoration/rollback to a previous article version.
- Republishing an ARCHIVED article directly (must go through documented
  future-scope process, not implemented now).
- Mandatory paid external AI services — any LLM integration is optional and
  must not be required for the application to function.
- Complex multi-agent orchestration frameworks.

## Explicit Scope Boundaries Requiring Acknowledgment

- Security boundary (from intent): the Knowledge Agent must never access
  DRAFT, ARCHIVED, or soft-deleted articles, must never fabricate answers
  beyond retrieved context, and must never leak content outside a user's
  permitted scope.
- Hackathon-only credential set is not a durable identity system.
- No guarantee of retrieval performance/scale beyond a small demo dataset.

---
Next: [006-requirement-traceability.md](./006-requirement-traceability.md)
