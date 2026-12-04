# Agent Hooks — Equivalent Validation Scripts

## Honest Capability Statement

This project is developed using **Claude Sonnet running inside VS Code**.
Native Claude Code "hooks" (event-triggered automated actions) were not
confirmed to be available/configured in this environment. Rather than
claim hook usage that did not occur, this directory provides **PowerShell
validation scripts that serve as the hook equivalent**: they are run
manually by the agent/human at defined checkpoints (end of a task, end of
a phase, before requesting human approval) instead of being triggered
automatically by the tool itself.

If the installed Claude/Copilot integration in a future environment does
support native hooks, these scripts can be wired to the equivalent native
hook events (e.g., post-tool-use, pre-commit) without changing their
internal logic — only the trigger mechanism would change.

## Scripts

| Script | Purpose | Run from |
|---|---|---|
| `verify-backend.ps1` | `ruff format --check`, `ruff check`, `pytest` against the backend. | repo root (auto-resolves `backend/`) |
| `verify-frontend.ps1` | `npm run lint`, `npm run build` for the frontend. | repo root (auto-resolves `frontend/`) |
| `verify-repository.ps1` | Confirms `.gitignore` covers required patterns and (if git is initialized) that no forbidden paths are tracked (`.env`, `*.db`, `venv/`, `.venv/`, `node_modules/`, `frontend/dist/`, caches). | repo root |

## Usage

```powershell
# From the knowflow-ai repository root:
.\agent\hooks\verify-backend.ps1
.\agent\hooks\verify-frontend.ps1
.\agent\hooks\verify-repository.ps1
```

Each script prints concise `PASS`/`FAIL` output per check and an overall
verdict, and **exits with a non-zero status code if any check fails** —
so they can be chained with `; if ($LASTEXITCODE -ne 0) { ... }` or used as
a CI step later without modification.

## When These Must Be Run

- At the end of every `/implement-task` execution that touches backend
  code (`verify-backend.ps1`) or frontend code (`verify-frontend.ps1`).
- Before any human-approval checkpoint (all applicable scripts).
- As part of `/verify` (all three scripts, plus the manual demo-flow
  check).
- `verify-repository.ps1` should additionally be run once a git repository
  is initialized and before any push, to catch accidentally tracked
  secrets/build artifacts.

## Non-Negotiable Rule

These scripts must never be reported as "passing" in chat or in
`evidence/validation-report.md` without actually being executed in that
session. A skipped or not-yet-runnable script (e.g., `verify-backend.ps1`
before `backend/` exists) must be reported as **not run / not applicable
yet**, not as a pass.
