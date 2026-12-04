# ADR-004 — Browser Token Storage (localStorage) for the Hackathon

Status: Accepted (hackathon scope only — see "Production Alternative")
Related: [security-design.md](../security-design.md), SEC-002,
005-assumptions-and-scope.md (assumption 2)

## Context

The frontend must attach a JWT bearer token to authenticated requests.
Browser-based SPAs commonly choose between `localStorage`/`sessionStorage`
and secure, HTTP-only cookies for holding that token.

## Decision

For this hackathon delivery, store the JWT `access_token` in the browser's
`localStorage` and attach it via an Axios request interceptor as an
`Authorization: Bearer <token>` header.

## Alternatives Considered

1. **Secure HTTP-only cookie, backend-set** — more resistant to XSS token
   theft (JavaScript cannot read an HTTP-only cookie) and is the
   recommended production pattern — **not chosen for the hackathon**
   because it requires additional backend session/CSRF-protection work
   (`SameSite`, CSRF tokens, cookie-aware CORS configuration) that is
   disproportionate to a two-day local-only demo with trusted demo users.
2. **In-memory-only token (no persistence, lost on refresh)** — rejected:
   would force re-login on every page refresh during the live demo,
   working against the five-minute demonstrability goal.
3. **`localStorage`** — **chosen** for the hackathon: simple, no extra
   backend session machinery, token persists across refreshes, acceptable
   for a local, non-internet-facing demonstration with seeded demo
   accounts only.

## Consequences

- Positive: minimal implementation effort; straightforward Axios
  interceptor; good demo experience (survives page refresh).
- Negative: `localStorage` is readable by any JavaScript running on the
  page, so it is vulnerable to token theft via XSS in a real deployment —
  this is a known, explicitly documented trade-off, not an oversight.
- **Production alternative (documented, not implemented here):** migrate to
  secure, `HttpOnly`, `SameSite=Strict` cookies issued by the backend, plus
  CSRF-token protection on state-changing requests, and/or adopt an
  enterprise identity provider (e.g., Microsoft Entra ID) with its own
  token-handling guidance, as also noted for authentication in
  005-assumptions-and-scope.md.
