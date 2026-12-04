# AGENTS.md

This file is the **tool-independent source of truth** for any coding agent
(Claude Sonnet in VS Code, or any other agent) working on KnowFlow AI. Tool-
specific instructions (e.g. [CLAUDE.md](./CLAUDE.md)) must defer to this
file and may only add tool-specific execution detail — they must never
override these rules.

## 1. Source of Truth

- Approved files under `specs/` and `design/` (including
  `design/decisions/ADR-*.md`) are the source of truth for *what* to build
  and *why*. If an instruction conflicts with an approved spec/design file,
  stop and flag the conflict instead of guessing.
- An assigned file under `tasks/TASK-###-*.md` is the source of truth for
  *what to do right now*. Agents must read the assigned task fully before
  writing any code.

## 2. Traceability

- Every non-trivial code change must be traceable to at least one
  requirement ID (`FR-###`, `NFR-###`, `SEC-###`, `AI-###`) and, where
  applicable, an acceptance-criteria ID (`AC-###`).
- Important tests must reference the requirement/acceptance-criteria ID(s)
  they validate in their name or a comment (e.g.
  `def test_viewer_cannot_access_draft_article():  # AC-012, FR-032`).
- `specs/006-requirement-traceability.md` must be updated at the end of
  each approved implementation phase (Validation Status column), never
  marked `Passing` without an actual test run.

## 3. Non-Negotiable Rules

1. Backend authorization is mandatory and enforced server-side; the
   frontend must never be relied on as a security boundary (SEC-003).
2. DRAFT, ARCHIVED, and soft-deleted articles must never enter Knowledge
   Agent retrieval and must never be exposed to a role not permitted to see
   them (AI-001..AI-003, AI-007, SEC-007). A VIEWER or EDITOR directly
   requesting a restricted article by ID receives HTTP 404, never 403
   (ADR-002). ADMIN may access ARCHIVED articles directly for management.
3. The Knowledge Agent is **read-only** — it must never create, edit,
   publish, archive, or delete articles (AI-006).
4. Article edits (and publish/archive transitions that snapshot prior
   state) must save the version snapshot and apply the mutation in a single
   transaction; a failure must roll back both (FR-018, NFR-003).
5. AI answers must never be hardcoded (AI-009); retrieval must be built
   from the TF-IDF (or future pluggable) `RetrievalService`, not a
   keyword-to-answer map.
6. Automated tests must run against an isolated test database, never the
   local development database (SEC-009).
7. Do not leave required logic as `pass`, `TODO`, or a mock/placeholder in
   code that is presented as done.
8. Never log passwords, password hashes, JWT values, secrets, or full
   sensitive article content (SEC-008).
9. Never commit secrets; configuration must flow through environment
   variables documented in `.env.example` (SEC-004).

## 4. Working Rules for Agents

1. Inspect the repository before modifying files; do not assume file
   contents.
2. Preserve existing working code; do not overwrite user changes without
   explaining why.
3. Implement one approved phase or task at a time — do not jump ahead
   because the next step seems obvious.
4. Add tests together with the functionality they verify, not as an
   afterthought.
5. Do not claim a feature works without actually running it/its tests.
6. Do not generate or report fake test results.
7. Do not enforce roles only in the frontend; do not place database logic
   directly in route handlers (see `design/architecture.md` module
   boundaries).
8. Do not introduce frameworks/infrastructure beyond what specs/design
   call for (no microservices, queues, extra databases, etc.).
9. Use cross-platform paths in application code (`pathlib`/`os.path`, not
   hardcoded OS-specific separators) and Windows PowerShell-compatible
   commands when giving the human commands to run.
10. Stop at every human-approval boundary defined in the phase plan (see
    master prompt phases 0–14); do not proceed merely because the next
    phase is obvious.
11. Report failures honestly, including partial failures — never silently
    soften a failing validation run into an apparent success.
12. Do not claim that native Claude hooks, native slash commands, native
    skills, or any other specialized multi-agent tooling (some platforms
    offer dedicated multi-agent "droid"-style workflows) were used unless
    they were actually available in the current tool and were actually
    invoked. This project is built with **Claude Sonnet in VS Code only**;
    no such platform or specialized-agent tooling was used. The Markdown
    files under `agent/` are the **documented equivalents**, not claims of
    native feature usage.
13. Update `evidence/development-log.md` after every approved
    implementation phase with files changed, decisions, commands run, and
    actual results.

## 5. Phase Gate Discipline

Follow the phase order defined in the original project brief
(Intent → Specification → Design → Agentic Setup → Task Planning →
Foundation → Database → Auth → Categories → Articles → Version History →
AI Retrieval → Frontend → Integration & Quality → Documentation &
Presentation). Each phase requires explicit human approval before the next
begins. An agent must never silently skip, merge, or reorder phases.
