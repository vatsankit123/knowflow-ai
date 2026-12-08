# API overview

Condensed contract from [`design/api-design.md`](../design/api-design.md). Base
prefix `/api/v1`; JSON only. Interactive docs: `http://127.0.0.1:8000/docs`.
Every endpoint except `/health` and `/auth/login` needs
`Authorization: Bearer <token>`.

Standard error shape:

```json
{ "error": { "code": "FORBIDDEN", "message": "You do not have permission to perform this action." } }
```

| Group | Method and path | Who | Success | Main errors |
|---|---|---|---|---|
| Health | `GET /health` | public | 200 | |
| Auth | `POST /auth/login` | public | 200 token + user | 401 |
| Auth | `GET /auth/me` | any signed-in user | 200 | 401 |
| Categories | `GET /categories` | any | 200 active list | 401 |
| Categories | `GET /categories/{id}` | any | 200 | 401, 404 |
| Categories | `POST /categories` | ADMIN | 201 | 400, 403, 409 |
| Categories | `PATCH /categories/{id}` | ADMIN | 200 | 400, 403, 404, 409 |
| Categories | `DELETE /categories/{id}` | ADMIN | 200 (deactivates) | 403, 404 |
| Articles | `GET /articles` (page, page_size, search, category_id, tag, status, sort_by, sort_order) | any, role-scoped | 200 paged | 400, 401 |
| Articles | `GET /articles/{id}` | any, role-scoped | 200 | 401, 404 |
| Articles | `POST /articles` | ADMIN, EDITOR | 201 DRAFT | 400, 403, 404, 409 |
| Articles | `PATCH /articles/{id}` | ADMIN, EDITOR | 200 | 400, 403, 404, 409 |
| Articles | `POST /articles/{id}/publish` | ADMIN, EDITOR | 200 | 403, 404, 409 |
| Articles | `POST /articles/{id}/archive` | ADMIN | 200 | 403, 404, 409 |
| Articles | `DELETE /articles/{id}` | ADMIN | 200 (soft delete) | 403, 404 |
| Versions | `GET /articles/{id}/versions` | ADMIN, EDITOR | 200 newest first | 403, 404 |
| Versions | `GET /articles/{id}/versions/{n}` | ADMIN, EDITOR | 200 | 403, 404 |
| Agent | `POST /agent/ask` `{question}` | any | 200 `{question, answer, sources[<=3], grounded}` | 400, 401 |

Status codes: 200 read/update, 201 created, 400 invalid input, 401 missing or
invalid token, 403 role not allowed, 404 absent **or restricted for your role**
(never distinguished), 409 conflict or invalid state transition.

## Knowledge Agent response

Grounded:

```json
{
  "question": "How do I set up my local development environment?",
  "answer": "…text taken from the matching published article…",
  "sources": [
    { "article_id": 1, "title": "Setting Up Your Local Development Environment",
      "excerpt": "…", "relevance_score": 0.42, "url": "/articles/1" }
  ],
  "grounded": true
}
```

Not found: `"answer": "I could not find this information in the published knowledge base."`,
`"sources": []`, `"grounded": false`.
