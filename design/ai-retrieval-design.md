# AI Retrieval Design

Status: Draft — pending human approval
Related: [specs/003-non-functional-requirements.md](../specs/003-non-functional-requirements.md)
(AI-001..AI-010), [api-design.md](./api-design.md),
[ADR-003-local-retrieval.md](./decisions/ADR-003-local-retrieval.md)

## 1. Goal

Answer a natural-language question using **only** currently PUBLISHED,
non-deleted article content, returning a grounded answer with up to three
supporting sources, or an explicit no-information response — with no paid
LLM dependency (AI-008, NFR-011) and no hardcoded answer map (AI-009).

## 2. Ask-AI Sequence

```mermaid
sequenceDiagram
    participant FE as Frontend (Ask AI page)
    participant R as POST /agent/ask
    participant Agent as agent_service
    participant Retr as retrieval_service
    participant DB as articles table

    FE->>R: {question} + Bearer token
    R->>R: auth + validate non-empty question (FR-039)
    R->>Agent: ask(user, question)
    Agent->>Retr: search_published_articles(question, top_k=3)
    Retr->>DB: SELECT articles WHERE status='PUBLISHED' AND is_deleted=false
    DB-->>Retr: published, non-deleted articles
    Retr->>Retr: build/reuse TF-IDF index over chunked sections
    Retr->>Retr: vectorize question, cosine similarity vs. all chunks
    Retr->>Retr: filter by AI_SIMILARITY_THRESHOLD, take top 3 distinct articles
    alt no chunk meets threshold
        Retr-->>Agent: []
        Agent-->>R: {answer: no-info message, sources: [], grounded: false}
    else matches found
        Retr-->>Agent: ranked [(article, excerpt, score)]
        Agent->>Agent: compose answer from retrieved excerpts only
        Agent-->>R: {answer, sources[<=3], grounded: true}
    end
    R-->>FE: 200 response
    R->>R: log question length + elapsed_ms (no full content)
```

## 3. Retrieval Abstraction

```python
class RetrievalService:
    def index_published_articles(self, articles: list[Article]) -> None: ...
    def search_published_articles(self, question: str, top_k: int = 3) -> list[RetrievedChunk]: ...
    def refresh_index(self) -> None: ...
```

- `RetrievedChunk` carries `article_id`, `title`, `excerpt`, `score`,
  `url`.
- This interface is provider-independent by design: the default
  implementation (`TfidfRetrievalService`) can later be swapped for a
  Sentence-Transformers/FAISS/Chroma/pgvector-backed implementation without
  changing `agent_service` or the API contract (documented explicitly so
  the hackathon scope doesn't block future evolution).

## 4. Default Implementation: TF-IDF + Cosine Similarity

1. **Source set** (AI-001..AI-003, AI-007): query only
   `status = PUBLISHED AND is_deleted = false` articles at index-build
   time — DRAFT, ARCHIVED, and soft-deleted articles are excluded at the
   SQL level, not filtered after the fact, so they can never leak into
   results.
2. **Chunking strategy**: each article is split into sections using a
   simple heuristic — paragraphs/headings separated by blank lines or
   markdown-style `#`/`##` headings — bounded to roughly 500-1000
   characters per chunk, with the article `title` prepended to each chunk's
   text so title-only matches still rank well.
3. **Index build** (`index_published_articles`): `sklearn.feature_extraction.text.TfidfVectorizer`
   fit over all chunk texts across all published articles; given the small
   demo dataset, the index may be rebuilt synchronously on each
   `refresh_index()` call rather than maintained incrementally (documented
   limitation — does not scale to a large knowledge base).
4. **Query**: the incoming question is transformed with the **same fitted
   vectorizer** (`transform`, not `fit_transform`), then
   `cosine_similarity(question_vec, chunk_matrix)` ranks all chunks.
5. **Thresholding** (AI-010): a chunk only qualifies if
   `score >= settings.AI_SIMILARITY_THRESHOLD` (environment-configurable,
   e.g. default `0.15`–`0.2`, tunable without code changes).
6. **Deduplication & limit** (FR-042): results are grouped by
   `article_id` (best-scoring chunk per article kept), sorted descending by
   score, and truncated to at most **3** distinct articles.
7. **No-answer path** (AI-005, FR-041): if zero chunks clear the threshold,
   return `{"grounded": false, "sources": [], "answer": "I could not find
   this information in the published knowledge base."}` — this exact
   no-information behavior, never a guessed answer.
8. **Answer composition** (AI-009): the `answer` text for a grounded
   response is assembled directly from the top-ranked excerpt(s) — no
   per-question hardcoded string table; if an optional LLM is enabled (§6),
   it only rephrases the retrieved excerpts, it does not invent facts
   outside them.

## 5. Retrieval Refresh Triggers (FR-043, AI-007)

`refresh_index()` is called by `article_service` immediately after any of:

- Publish (article newly eligible → added to index).
- Edit of an already-PUBLISHED article (content changed → re-indexed).
- Archive (article must disappear from index immediately).
- Soft delete (article must disappear from index immediately).

For the hackathon dataset size, a full synchronous rebuild on each trigger
is acceptable and simplest to reason about; this is explicitly documented
as not scaling to large knowledge bases (future: incremental/async index
updates).

## 6. Optional LLM Augmentation (disabled by default)

- Controlled entirely by `LLM_ENABLED` (default `false`) and `LLM_API_KEY`
  environment variables — never hardcoded (AI-008, SEC-004).
- When enabled, `agent_service` passes **only** the retrieved excerpts (not
  the raw question-independent corpus) to the LLM with an explicit
  instruction to answer solely from the provided context and to say so if
  the context is insufficient.
- Source attribution (`sources` list) and the no-answer/`grounded=false`
  behavior are preserved identically regardless of whether the LLM path is
  active — the LLM augments phrasing, it does not replace the
  retrieval/grounding/attribution contract.
- If `LLM_ENABLED=true` but the call fails (network/key error), the service
  falls back to the deterministic TF-IDF-composed answer rather than
  breaking the request (AI-008).

## 7. Requirement Coverage

AI-001..AI-010, FR-038..FR-043, NFR-006, NFR-011.
