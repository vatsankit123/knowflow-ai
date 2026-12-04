# CLAUDE.md

Claude-Sonnet-specific working instructions for KnowFlow AI, used inside VS
Code. **[AGENTS.md](./AGENTS.md) remains the tool-independent source of
truth; this file only adapts those rules for how Claude Sonnet should work
in this environment.** If anything here conflicts with `AGENTS.md`,
`AGENTS.md` wins.

## Before Writing Any Code

1. Read [AGENTS.md](./AGENTS.md) in full.
2. Read the relevant specification file(s) under `specs/` for the feature
   in question (functional requirements, non-functional/security/AI
   requirements, acceptance criteria, assumptions, traceability matrix).
3. Read the relevant design file(s) under `design/` (architecture,
   database, API, security, AI-retrieval, and any ADR that governs the
   decision at hand).
4. Read the assigned task file under `tasks/TASK-###-*.md` end-to-end,
   including its "out-of-scope" and "definition of done" sections.
5. Inspect the existing code in the areas you are about to touch (read
   before writing) — do not assume a file's contents or structure.

## While Implementing

6. Avoid broad, unrelated changes. Touch only the files listed as expected
   to change in the assigned task, plus genuinely necessary adjacent
   changes (explain any addition to that list).
7. Implement one task at a time. Do not start the next task's scope while
   finishing the current one.
8. Add automated tests alongside the functionality being added, referencing
   requirement/acceptance-criteria IDs in test names or comments.
9. Never place business/authorization logic only in the frontend, and
   never place database access directly in route handlers — follow the
   layered module boundaries in `design/architecture.md`.
10. Never hardcode AI answers, and never let DRAFT/ARCHIVED/soft-deleted
    content enter retrieval, regardless of how convenient a shortcut might
    seem for a demo.

## After Implementing

11. Run the approved validation commands/scripts for what you changed
    (`agent/hooks/verify-backend.ps1`, `agent/hooks/verify-frontend.ps1`,
    and/or `agent/hooks/verify-repository.ps1`) — see
    [agent/hooks/hooks.md](./agent/hooks/hooks.md) for why these scripts
    are the hook equivalent in this environment.
12. Update `specs/006-requirement-traceability.md` validation statuses only
    to reflect what you actually ran and observed.
13. Report results honestly: files created/changed, commands executed,
    actual test output (pass/fail counts), limitations, and the next
    proposed task. Never report success for a check that failed or was
    skipped.
14. Stop at the human-approval boundary for the current phase/task and wait
    — do not continue into the next task or phase automatically.

## Hard Constraints for This Environment

- Use Windows PowerShell-compatible commands when instructing or running
  terminal commands (this workspace is Windows-based).
- Never print or embed secret values (JWT secret, `.env` contents, API
  keys) in chat output, code comments, or committed files.
- Do not claim that native Claude Code hooks, native slash commands, native
  Claude skills, or any other specialized multi-agent platform/tooling were
  used unless they are actually present and were actually invoked in this
  session. This project uses **Claude Sonnet in VS Code only**. The
  `agent/commands/*`, `agent/skills/*`, and `agent/hooks/*` Markdown/script
  files in this repository are the documented, honestly-labeled equivalents
  used instead.
- Do not overwrite a user's in-progress or working code without first
  explaining what will change and why.
- Do not install dependencies, initialize databases, or generate
  implementation code outside of an explicitly approved phase/task.

## Quick Reference: Where Things Live

| Need | Look here |
|---|---|
| Business intent | `specs/001-project-intent.md` |
| Functional requirements | `specs/002-functional-requirements.md` |
| Non-functional/security/AI requirements | `specs/003-non-functional-requirements.md` |
| Acceptance criteria | `specs/004-acceptance-criteria.md` |
| Assumptions & scope | `specs/005-assumptions-and-scope.md` |
| Traceability matrix | `specs/006-requirement-traceability.md` |
| Architecture & module boundaries | `design/architecture.md` |
| Database schema & transactions | `design/database-design.md` |
| API contract | `design/api-design.md` |
| Auth/RBAC design | `design/security-design.md` |
| AI retrieval design | `design/ai-retrieval-design.md` |
| Key trade-off rationale | `design/decisions/ADR-*.md` |
| Reusable workflows | `agent/commands/*.md` |
| Reusable domain skills | `agent/skills/*.md` |
| Validation scripts (hook equivalents) | `agent/hooks/*.ps1`, `agent/hooks/hooks.md` |
| Development history | `evidence/development-log.md` |
| Skill usage record | `evidence/skills-usage.md` |
