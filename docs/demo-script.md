# Five-minute demo script

Run on the local seeded system. Roughly 5 minutes; times are targets. Keep two
browser windows (or one normal and one private) so you can switch users without
logging out each time, or simply use **Log out** between steps.

**Before you start** (not part of the five minutes): backend on
`http://127.0.0.1:8000`, frontend on `http://localhost:5173`, database seeded
(`python -m app.database.seed`), login page open. In development builds the
login page has **ADMIN / EDITOR / VIEWER** quick-fill buttons.

| # | Time | Who | Say | Do | Expect |
|---|---|---|---|---|---|
| 1 | 0:00 | none | "KnowFlow AI is an internal wiki with a Knowledge Agent that only answers from approved articles." | Show the login page. | |
| 2 | 0:20 | Editor | "An editor drafts a new article." | Click **EDITOR**, **Sign in**, **+ Create article**. Title `Rotating API Keys Safely`, category `Best Practices`, tags `security, api-keys`, content: a short paragraph about rotating keys quarterly and revoking the old key only after traffic moves. Click **Save draft**. | Article page with a **DRAFT** badge. |
| 3 | 1:00 | Viewer | "A viewer must not see unpublished content." | **Log out**, sign in as **VIEWER**. Search `API keys`, then paste the draft's URL into the address bar. | "No articles found", then "Article not found" (HTTP 404, not 403, so its existence is not revealed). |
| 4 | 1:40 | Editor | "The editor publishes it." | Log out, sign in as **EDITOR**, open the article, click **Publish**. | Badge changes to **PUBLISHED**. |
| 5 | 2:10 | Viewer | "Now the viewer can find it." | Log out, sign in as **VIEWER**, search `API keys`, open the article. | Article opens; no Edit, Publish or Version history buttons. |
| 6 | 2:40 | Viewer | "The Knowledge Agent answers from published content and cites its source." | Click **Ask AI**, ask `How should I rotate API keys without downtime?`, click **Ask**. | **Grounded** badge, answer text, a source card with a match score and **View full article**. |
| 7 | 3:10 | Viewer | "If the knowledge base has no answer, it says so." | Ask `What is the airspeed velocity of an unladen swallow?` | "I could not find this information in the published knowledge base." |
| 8 | 3:30 | Editor | "Edits keep history." | Log out, sign in as **EDITOR**, open the article, **Edit**, change `quarterly` to `every 90 days`, add change summary `Clarified cadence`, **Save changes**. Click **Version history**, then **View snapshot**. | Version list with the summary; the snapshot shows the earlier text. |
| 9 | 4:10 | Admin | "Only an admin can archive." | Log out, sign in as **ADMIN**, open the article, click **Archive**, confirm. | Badge **ARCHIVED**. |
| 10 | 4:35 | Viewer | "Archived content disappears for everyone but admins, including the agent." | Log out, sign in as **VIEWER**, open the article URL, then ask the agent the same question as step 6. | "Article not found"; the agent now returns the not-found message. |

**Close (4:50):** "Backend permissions, a read-only retrieval-based agent with no
paid AI service, atomic version history, and 99 passing backend tests."

## If something goes wrong

- Login page says it cannot reach the API: the backend is not running or the origin
  in `CORS_ALLOWED_ORIGIN` does not match the address in the browser.
- The agent says nothing found in step 6: the article must be **PUBLISHED**, and the
  question should share words with the article text.
- Reset to a clean state: delete `backend/data/knowflow.db`, then rerun
  `python -m app.database.seed`.
