# 001 — Project Intent

## 1. Project Name

KnowFlow AI — AI-Powered Internal Mini Wiki

## 2. Business Problem

Important technical knowledge is commonly scattered across emails, chat
threads, documents, support tickets, and individual notes. Employees spend
significant time searching for reliable setup instructions, troubleshooting
procedures, support processes, and engineering best practices. Traditional
keyword search frequently fails when a user's question is phrased
differently from the wording used in the original source material, causing
repeated manual effort and inconsistent answers.

## 3. Target Users

- **ADMIN** — Manages categories, governs the full article lifecycle
  (including archiving), and has complete visibility into all content.
- **EDITOR** — Creates and maintains knowledge articles, publishes them, and
  can view all drafts, but cannot archive content or manage categories.
- **VIEWER** — Browses, searches, and asks questions against the
  organization's published knowledge only.

## 4. Intended Business Outcome

Provide a lightweight internal wiki where authorized staff maintain
knowledge articles, and where employees can retrieve approved information
through ordinary browsing, keyword search, filters, or natural-language
questions — reducing time spent hunting for scattered information and
improving the reliability of answers people act on.

## 5. Core User Journey

1. An Editor drafts a new knowledge article (status: DRAFT).
2. A Viewer cannot see or access the draft.
3. The Editor publishes the article (status: PUBLISHED).
4. The Viewer finds and opens the article through search or browsing.
5. The Viewer asks the Knowledge Agent a related natural-language question.
6. The Knowledge Agent returns a grounded answer with a link to the
   supporting article.
7. The Editor later updates the article; the prior version is preserved as
   history.
8. An Admin eventually archives the article (status: ARCHIVED).
9. The Viewer and the Knowledge Agent can no longer access the archived
   article.

## 6. AI Value Proposition

The Knowledge Agent allows employees to ask questions in plain language
instead of manually opening and reading multiple articles. It retrieves
relevant passages from approved content, synthesizes a direct answer, and
always cites the source article(s) that support that answer, so users can
verify the information for themselves.

## 7. Security Boundary

The Knowledge Agent must never retrieve or expose:

- DRAFT articles
- ARCHIVED articles
- Soft-deleted articles
- Unsupported external information (content outside the knowledge base)
- Content outside the authenticated user's permitted scope

If the published knowledge base does not contain sufficiently relevant
information for a question, the system must return a clear no-information
response rather than inventing or guessing an answer.

## 8. Delivery Constraints

- Achievable by a small team in approximately two working days.
- Fully runnable on a local developer machine, no cloud dependency.
- Demonstrable end-to-end in under five minutes.
- Must work without a paid LLM/AI service (local retrieval by default).
- Built as a modular monolith — no microservices, message queues, or
  container orchestration.
- Implementation and process must visibly demonstrate specification-first,
  agentic development practices (not a single unstructured prompt).
- Understandable and explainable by an early-career developer.

## 9. Success Indicators

- An Editor can create a draft article that a Viewer cannot access.
- Publishing an article makes it visible to all authenticated roles and
  searchable by Viewers.
- A Viewer's natural-language question returns a grounded answer with at
  least one cited source article when relevant content exists.
- An unsupported/irrelevant question returns an explicit "no information
  found" response rather than a fabricated answer.
- Editing a published article preserves the previous version as history.
- Archiving an article immediately removes it from Viewer access and from
  future Knowledge Agent retrieval.
- The full journey (draft → publish → search → ask AI → version → archive)
  can be demonstrated live in under five minutes.

## 10. Out-of-Scope Items (for this initial delivery)

- Microservices, Kubernetes, message queues, event streaming, service mesh.
- Multiple databases or complex cloud deployment.
- Full enterprise identity-provider integration (e.g., Microsoft Entra ID) —
  documented as a future improvement, demo uses local JWT auth instead.
- Rich-text/WYSIWYG editing — plain text/markdown content only.
- Document ingestion pipelines (PDF/Word/etc.).
- Email notifications.
- Complex multi-agent orchestration — a single grounded-retrieval Knowledge
  Agent workflow only.
- Advanced analytics or usage dashboards.
- Article restoration from the archived state.
- Mandatory paid external LLM services (optional, env-gated only).
