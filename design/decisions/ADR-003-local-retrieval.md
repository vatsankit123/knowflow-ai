# ADR-003 — Local TF-IDF Retrieval as the Default AI Backend

Status: Accepted
Related: [ai-retrieval-design.md](../ai-retrieval-design.md),
AI-008, AI-009, AI-010, NFR-011

## Context

The Knowledge Agent must return grounded, source-attributed answers from
PUBLISHED articles, must work without any paid LLM API key, must not use a
hardcoded answer map, and must support a configurable relevance threshold.

## Decision

Use **scikit-learn TF-IDF vectorization + cosine similarity** as the
default and required retrieval implementation, exposed behind a
provider-independent `RetrievalService` interface
(`index_published_articles`, `search_published_articles`, `refresh_index`).

## Alternatives Considered

1. **Hardcoded answer map / keyword-to-answer dictionary** — rejected:
   explicitly forbidden (AI-009); does not generalize to new articles or
   question phrasing; not a genuine retrieval mechanism.
2. **Mandatory paid LLM API (e.g., hosted completion model) as the only
   path** — rejected: violates the "must work without a paid LLM service"
   constraint (AI-008, NFR-011) and would block offline/no-network
   demonstration.
3. **Dense embeddings (Sentence-Transformers) + vector index (FAISS/Chroma)
   as the default** — rejected for *default* status: heavier dependency
   footprint and download/model-loading time work against the two-day
   delivery window and simple local run story, though it remains a valid
   future upgrade.
4. **TF-IDF + cosine similarity (scikit-learn)** — **chosen**: pure-Python/
   scikit-learn, no network calls, no model downloads, fast to build and
   explain to an early-career developer, and sufficient for a small demo
   corpus of a handful of articles.

## Consequences

- Positive: the full AI feature works offline, with zero external
  dependencies beyond `scikit-learn`, satisfying AI-008/NFR-011 by
  construction rather than by fallback logic alone.
- Positive: the `RetrievalService` abstraction isolates this choice — a
  later swap to Sentence-Transformers/FAISS/Chroma/pgvector requires
  implementing the same three methods, not rewriting `agent_service` or the
  API contract.
- Negative: TF-IDF is a lexical (term-overlap) method, not semantic —
  questions phrased very differently from the source article's wording may
  score below threshold and correctly fall back to the no-information
  response rather than a wrong grounded answer (acceptable given the
  no-hallucination requirement).
- Negative: rebuilding the index synchronously before/after each mutating
  event does not scale to a large article set — explicitly documented as a
  known limitation, not a defect, given the hackathon dataset size.
- The optional, disabled-by-default LLM augmentation path (see
  ai-retrieval-design.md §6) only rephrases retrieved excerpts; it never
  replaces this retrieval step or the grounding/no-answer contract.
