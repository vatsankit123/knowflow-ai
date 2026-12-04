# Skill: grounded-retrieval-builder

## Purpose

Build and verify the Knowledge Agent's retrieval path so that it is
genuinely grounded: indexed only from approved content, properly
thresholded, source-attributed, and never hardcoded.

## When to Use

During `/implement-task` for TASK-007 (AI retrieval), and during `/review`
whenever retrieval or agent code changes.

## Inputs

- `design/ai-retrieval-design.md` (chunking, TF-IDF, threshold, refresh
  rules).
- `design/decisions/ADR-003-local-retrieval.md`.
- `specs/003-non-functional-requirements.md` (AI-001..AI-010).
- `specs/004-acceptance-criteria.md` (AC-025..AC-031).

## Steps

1. Implement `RetrievalService.index_published_articles` to query only
   `status = PUBLISHED AND is_deleted = false` articles directly at the SQL
   level (not via post-filtering a larger result set).
2. Implement paragraph/heading-based chunking (~500–1000 characters per
   chunk), prepending the article title to each chunk's text.
3. Build the TF-IDF matrix (`scikit-learn`) over all chunks;
   `transform` (not `fit_transform`) the incoming question against the same
   fitted vectorizer.
4. Rank chunks by cosine similarity; filter by
   `settings.AI_SIMILARITY_THRESHOLD` (read from environment, not a literal
   constant); group by article and keep the best-scoring chunk per article;
   truncate to at most 3 distinct articles.
5. When zero chunks clear the threshold, return
   `grounded=false`, `sources=[]`, and the exact specified no-information
   message — never a best-guess answer.
6. Compose the `answer` field only from the retrieved excerpt(s) — do not
   introduce a lookup table keyed by question text.
7. Wire `refresh_index()` to be called after publish, edit-of-published,
   archive, and soft-delete operations in `article_service`.
8. If optional LLM augmentation is enabled via environment variables, pass
   it only the retrieved excerpts with an instruction to answer solely from
   context; on any LLM failure, fall back to the deterministic TF-IDF
   answer rather than erroring out.
9. Add tests: published article retrievable; draft never retrievable;
   archived never retrievable; soft-deleted never retrievable; irrelevant
   question → `grounded=false`; grounded answer has 1–3 valid sources;
   archiving an article removes it from a subsequent, previously-matching
   query.

## Outputs

- `backend/app/services/retrieval_service.py`,
  `backend/app/services/agent_service.py`, supporting schemas/routes, and
  `backend/app/tests/test_agent.py`.

## Restrictions

- Must not use a hardcoded answer map (AI-009).
- Must not retrieve DRAFT, ARCHIVED, or soft-deleted articles under any
  code path (AI-001..AI-003, AI-007).
- Must not require an LLM API key for the application to function
  (AI-008).
- Must not return more than 3 sources (FR-042).

## Validation Expectations

- All retrieval-specific tests in `backend/app/tests/test_agent.py` pass.
- A manual spot-check question against a seeded PUBLISHED article returns
  `grounded=true` with that article as a source.
- A manual spot-check question unrelated to any seeded article returns
  `grounded=false` with empty sources.
