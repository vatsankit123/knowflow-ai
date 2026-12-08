# Presentation outline (six slides, about five minutes plus the live demo)

## Slide 1: Problem and solution (45 s)
- Knowledge is scattered across email, chat and tickets; keyword search misses
  differently phrased questions.
- KnowFlow AI: one wiki with a controlled lifecycle and a Knowledge Agent that
  answers only from approved articles and cites them.
- No paid AI service needed; runs on one laptop.

## Slide 2: Users, features and lifecycle (45 s)
- Roles: ADMIN (govern and archive), EDITOR (write and publish), VIEWER (read and ask).
- Features: search and filters, version history, categories, Ask AI.
- Lifecycle diagram: DRAFT, PUBLISHED, ARCHIVED, plus soft delete (see README section 5).

## Slide 3: Architecture (45 s)
- Modular monolith: React SPA, FastAPI layers (routes, services, repositories), SQLite.
- Why not microservices: two-day scope, five-minute demo, one deployable unit (ADR-001).
- Diagram: [`docs/architecture.md`](architecture.md).

## Slide 4: Database and security (60 s)
- Six tables; version snapshot and change in one transaction.
- bcrypt passwords, JWT expiry, server-side role checks on every route.
- 404 (not 403) for restricted articles so their existence is not revealed (ADR-002).
- Honest trade-off: token in localStorage for the demo (ADR-004).
- Diagram: [`docs/database-design.md`](database-design.md).

## Slide 5: Knowledge Agent workflow and live demo (about 5 min demo)
- Only PUBLISHED, non-deleted articles are indexed; TF-IDF chunks and cosine
  similarity; threshold decides grounded or not; at most three cited sources.
- Read-only, no hardcoded answers, no LLM required (ADR-003).
- Live demo: follow [`demo-script.md`](demo-script.md).

## Slide 6: Agentic methodology, trade-offs, limitations, future scope (60 s)
- Specification-first phases with human approval gates; requirement and acceptance
  IDs traced to tests (`specs/006-requirement-traceability.md`).
- **Honest tooling statement:** Markdown commands, skills and validation scripts under
  `agent/` were followed by hand; no native Claude Code hooks, slash commands, skills or
  multi-agent platform were used. Tasks 1-7 ran in VS Code; tasks 8-10 ran in a Claude
  cloud workspace session (details in the README).
- Evidence: 99 backend tests, frontend lint and build, 19-step browser walkthrough,
  independent review with no Critical or High findings
  ([`evidence/`](../evidence)).
- Limitations: lexical retrieval, retrieval index not concurrency-safe, weak default JWT
  secret if `.env` is skipped, no rate limiting.
- Future: embedding retrieval, optional LLM synthesis, SSO and cookie sessions,
  migrations and PostgreSQL, audit logging, end-to-end tests in CI.
