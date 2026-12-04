# TASK-007 — AI Retrieval (Knowledge Agent)

## 1. Task ID and Title

TASK-007 — TF-IDF Grounded Retrieval and the Knowledge Agent Endpoint

## 2. Objective

Implement the provider-independent `RetrievalService` (TF-IDF + cosine
similarity default), the `agent_service` orchestration, and
`POST /api/v1/agent/ask`, wired to refresh on every article mutation that
affects the PUBLISHED, non-deleted content set.

## 3. Requirement IDs

FR-038, FR-039, FR-040, FR-041, FR-042, FR-043, AI-001, AI-002, AI-003,
AI-004, AI-005, AI-006, AI-007, AI-008, AI-009, AI-010, NFR-006, NFR-011.

## 4. Acceptance-Criteria IDs

AC-025, AC-026, AC-027, AC-028, AC-029, AC-030, AC-031.

## 5. Design-Document References

- `design/ai-retrieval-design.md` (all sections).
- `design/decisions/ADR-003-local-retrieval.md`.
- `design/api-design.md` §6 (agent endpoint contract).

## 6. Dependencies

TASK-002 (articles table), TASK-005 (publish/archive/soft-delete mutation
points to call `refresh_index()` from), TASK-006 (edit-of-published also
must trigger refresh).

## 7. Inputs

`AI_SIMILARITY_THRESHOLD` (and optional `LLM_ENABLED`/`LLM_API_KEY`) from
`core/config.py` (TASK-001).

## 8. Expected Outputs

- A question matching a seeded PUBLISHED article returns `grounded=true`
  with 1–3 sources.
- A question matching only a DRAFT or ARCHIVED article returns
  `grounded=false` (no leakage).
- An irrelevant question returns `grounded=false`, empty sources, the exact
  no-information message.
- Archiving/soft-deleting a previously-matching article removes it from
  later answers.

## 9. Files Expected to be Created or Changed

```
backend/app/schemas/agent.py
backend/app/services/retrieval_service.py
backend/app/services/agent_service.py
backend/app/api/routes/agent.py
backend/app/services/article_service.py   (call refresh_index() after publish/edit/archive/delete)
backend/app/main.py                       (register agent router)
backend/app/tests/test_agent.py
```

## 10. Detailed Implementation Steps

1. `schemas/agent.py`: `AskRequest {question}`, `AskResponse {question,
   answer, sources, grounded}`, `SourceItem {article_id, title, excerpt,
   relevance_score, url}` matching `design/api-design.md` §6 exactly.
2. `services/retrieval_service.py` (`TfidfRetrievalService` implementing
   the `RetrievalService` interface from `design/ai-retrieval-design.md`
   §3):
   - `index_published_articles()`: query `status='PUBLISHED' AND
     is_deleted=false` directly in SQL (AI-001..AI-003, AI-007).
   - Chunk each article's content by paragraph/heading boundaries into
     ~500–1000 character sections (approved decision), prepending the
     article title to each chunk.
   - Fit a `TfidfVectorizer` over all chunks; keep the fitted vectorizer
     and the chunk→article mapping in memory.
   - `search_published_articles(question, top_k=3)`: `transform` the
     question with the same vectorizer, rank by cosine similarity, filter
     by `settings.AI_SIMILARITY_THRESHOLD` (AI-010), dedupe to the
     best-scoring chunk per article, truncate to 3 (FR-042).
   - `refresh_index()`: re-run `index_published_articles()` synchronously
     (approved small-dataset trade-off, documented as not scaling).
3. `services/agent_service.py`: validates non-empty `question` (FR-039),
   calls `retrieval_service.search_published_articles()`, composes
   `answer` from the retrieved excerpt(s) only (AI-009), returns the exact
   no-information response when nothing clears the threshold (AI-005,
   FR-041), logs question length + elapsed time only (no full question/
   article content — SEC-008).
4. Optional LLM path (disabled by default via `LLM_ENABLED=false`): if
   enabled, pass only the retrieved excerpts to the LLM with an
   answer-only-from-context instruction; on any failure, fall back to the
   deterministic TF-IDF-composed answer (AI-008).
5. `api/routes/agent.py`: `POST /agent/ask`, any authenticated role.
6. In `article_service.py`, call `retrieval_service.refresh_index()`
   immediately after: publish, edit-of-an-already-PUBLISHED article,
   archive, and soft-delete (FR-043, AI-007) — completing the integration
   seam left open in TASK-005.

## 11. Required Tests

- `test_agent.py::test_ask_valid_question` (TEST-035)
- `test_agent.py::test_reject_empty_question` (TEST-036)
- `test_agent.py::test_published_article_retrievable_ac025` (TEST-037)
- `test_agent.py::test_draft_article_never_retrieved_ac026` (TEST-038)
- `test_agent.py::test_archived_article_never_retrieved_ac027` (TEST-039)
- `test_agent.py::test_no_hardcoded_answer_map` (TEST-040) — asserts the
  answer text changes when the underlying article content changes, proving
  it is derived, not a fixed string.
- `test_agent.py::test_irrelevant_question_grounded_false_ac028` (TEST-041)
- `test_agent.py::test_grounded_answer_has_valid_1_to_3_sources_ac029` (TEST-042)
- `test_agent.py::test_archiving_removes_article_from_later_retrieval_ac030` (TEST-043)
- `test_agent.py::test_works_without_llm_api_key_ac031` (TEST-044)
- `test_agent.py::test_similarity_threshold_configurable_via_env` (TEST-045)

## 12. Validation Commands

```powershell
cd backend
python -m ruff format --check .
python -m ruff check .
python -m pytest app/tests/test_agent.py -q
.\..\agent\hooks\verify-backend.ps1
```

## 13. Required Skills

- `agent/skills/grounded-retrieval-builder.md` — primary skill for this
  entire task.
- `agent/skills/acceptance-test-generator.md` — for the AC-025..AC-031
  tests.
- `agent/skills/rbac-security-reviewer.md` — confirm the agent endpoint
  requires authentication like every other endpoint (AI-006 read-only
  scope check).

## 14. Out-of-Scope Items

- Any dense/embedding-based retrieval backend (documented future upgrade
  path only — ADR-003).
- Mandatory LLM integration (remains optional and disabled by default).
- Frontend Ask-AI page (TASK-008).

## 15. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Synchronous full-index rebuild becomes slow as article count grows | Documented known limitation (small-dataset-only); out of scope to optimize now. |
| TF-IDF lexical mismatch causes a relevant question to score below threshold | Acceptable per AI-005/no-hallucination requirement — falls back to no-information response rather than a wrong grounded answer; threshold remains tunable (AI-010). |
| Forgetting to call `refresh_index()` from one of the four trigger points | Explicit test `test_archiving_removes_article_from_later_retrieval_ac030` exercises the archive trigger; equivalent checks recommended for publish/edit/delete during `/review`. |

## 16. Definition of Done

- All required tests pass.
- Manual spot-check: a question about a seeded PUBLISHED article returns a
  grounded answer with that article as a source; an unrelated question
  returns the no-information response.
- No LLM API key present in the environment and the feature still works
  end-to-end.

## 17. Human-Approval Checkpoint

Stop after this task's validation commands are run and results reported.
Do not begin TASK-008 until the human director approves.
