# ADR-001 — Modular Monolith Architecture

Status: Accepted
Related: [architecture.md](../architecture.md), NFR-001, NFR-004, NFR-010

## Context

KnowFlow AI must be delivered in approximately two working days, run
entirely on a local machine, and be demonstrable in under five minutes. The
master prompt explicitly excludes microservices, Kubernetes, message
queues, event streaming, service mesh, and multiple databases.

## Decision

Build KnowFlow AI as a **single modular monolith**: one FastAPI process, one
SQLite database, one React/Vite SPA — internally organized into distinct
layers (routes, services, repositories, models, schemas, core) with clear
module boundaries, instead of splitting into separate deployable services.

## Alternatives Considered

1. **Microservices** (e.g., separate auth service, content service, AI
   service) — rejected: adds inter-service networking, deployment
   complexity, and operational overhead with no benefit at this scale;
   directly conflicts with delivery constraints and explicit exclusions.
2. **Single unstructured script/monolith** (no internal layering) —
   rejected: would make RBAC enforcement, transactional version snapshots,
   and retrieval-refresh rules hard to reason about and test in isolation;
   conflicts with NFR-004 (maintainability) and NFR-005 (testability).
3. **Modular monolith with layered internal boundaries** — **chosen**:
   keeps one deployable unit (simple to run/demo locally) while still
   giving each concern (auth, articles, retrieval) an isolated, testable
   module.

## Consequences

- Positive: simplest possible local run/demo story (`uvicorn` + `vite`);
  one database file; straightforward Pytest setup; still readable/explain-
  able by an early-career developer.
- Positive: layering still allows swapping the retrieval implementation
  later (see ADR-003) without a rewrite.
- Negative: does not horizontally scale across machines — acceptable,
  since that is explicitly out of scope.
- Negative: a bug in one module can in principle affect the whole process
  (no service-level isolation) — mitigated by RBAC enforcement at the
  dependency layer and automated tests per module.
