"""Idempotent seed script: demo users, categories, and sample articles
(TASK-002 step 10; master-brief seed-data requirements).

Running this script repeatedly must never create duplicate rows: users are
upserted by email, categories by name, and articles are created only if an
article with the same title does not already exist.

Demo credentials (local demonstration only — see
specs/005-assumptions-and-scope.md assumption 8, NOT production-safe):
  admin@knowflow.local  / AdminPass123!
  editor@knowflow.local / EditorPass123!
  viewer@knowflow.local / ViewerPass123!
"""

from datetime import UTC, datetime, timedelta

from passlib.context import CryptContext

from app.core.tags import normalize_tag_names
from app.database.init_db import init_db
from app.database.session import SessionLocal
from app.models.article import Article
from app.models.category import Category
from app.models.enums import ArticleStatus, UserRole
from app.models.tag import Tag
from app.models.user import User

# TASK-003 will formalize this wrapper into core/security.py without changing
# the stored hash format (bcrypt via Passlib, pinned bcrypt==4.0.1).
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _hash_password(password: str) -> str:
    return _pwd_context.hash(password)


DEMO_USERS = [
    {
        "email": "admin@knowflow.local",
        "name": "Ada Admin",
        "role": UserRole.ADMIN,
        "password": "AdminPass123!",
    },
    {
        "email": "editor@knowflow.local",
        "name": "Eli Editor",
        "role": UserRole.EDITOR,
        "password": "EditorPass123!",
    },
    {
        "email": "viewer@knowflow.local",
        "name": "Vic Viewer",
        "role": UserRole.VIEWER,
        "password": "ViewerPass123!",
    },
]

DEMO_CATEGORIES = [
    {"name": "Application Setup", "description": "Getting a working environment up and running."},
    {"name": "Troubleshooting", "description": "Diagnosing and resolving common issues."},
    {"name": "Production Support", "description": "Operating and supporting live deployments."},
    {"name": "Best Practices", "description": "Recommended conventions for the team."},
    {"name": "FAQs", "description": "Frequently asked questions and short answers."},
]

DEMO_ARTICLES = [
    {
        "title": "Setting Up Your Local Development Environment",
        "category": "Application Setup",
        "status": ArticleStatus.PUBLISHED,
        "tags": ["setup", "environment", "onboarding"],
        "creator_email": "editor@knowflow.local",
        "publisher_email": "admin@knowflow.local",
        "content": (
            "## Overview\n\n"
            "This guide walks a new team member through setting up a local "
            "development environment for KnowFlow AI. Follow the steps in "
            "order; each one assumes the previous step completed without "
            "errors.\n\n"
            "## Prerequisites\n\n"
            "Install Python 3.11 or newer and Node.js 18 or newer before "
            "starting. Confirm both are on your PATH by running `python "
            "--version` and `node --version` in a terminal. You will also "
            "need Git configured with your corporate email address.\n\n"
            "## Backend Setup\n\n"
            "Clone the repository, then create a virtual environment inside "
            "the backend folder with `python -m venv .venv`. Activate it and "
            "install dependencies with `pip install -r requirements.txt`. "
            "Copy `.env.example` to `.env` and adjust values for your "
            "machine; never commit the real `.env` file. Run the database "
            "initialization script before starting the server for the "
            "first time.\n\n"
            "## Frontend Setup\n\n"
            "From the frontend folder, run `npm install` followed by `npm "
            "run dev`. The development server proxies API requests to the "
            "backend, so start the backend first.\n\n"
            "## Verifying the Setup\n\n"
            "Open the backend's `/health` endpoint and confirm it reports "
            "`database: connected`. Then open the frontend in a browser and "
            "confirm the login page loads without console errors. If "
            "either check fails, re-read the prerequisite versions before "
            "asking for help in the team channel.\n\n"
            "## Common Pitfalls\n\n"
            "The most common setup mistake is forgetting to activate the "
            "virtual environment before installing dependencies, which "
            "installs packages globally instead. The second most common "
            "mistake is a stale `.env` file left over from a previous "
            "project; always regenerate it from `.env.example`."
        ),
    },
    {
        "title": "Troubleshooting Common Login Failures",
        "category": "Troubleshooting",
        "status": ArticleStatus.PUBLISHED,
        "tags": ["troubleshooting", "login", "authentication"],
        "creator_email": "editor@knowflow.local",
        "publisher_email": "admin@knowflow.local",
        "content": (
            "## Overview\n\n"
            "Users occasionally report being unable to log in even with "
            "correct credentials. This article lists the most frequent "
            "causes and how support staff can resolve them quickly.\n\n"
            "## Symptom: Generic 'Invalid credentials' Message\n\n"
            "The API intentionally returns the same generic error for a "
            "wrong password, an unknown email, and a deactivated account, "
            "to avoid revealing which accounts exist. Ask the user to "
            "confirm the exact email address they used, including domain, "
            "and check for leading or trailing spaces introduced by "
            "copy-pasting.\n\n"
            "## Symptom: Account Was Recently Deactivated\n\n"
            "An administrator may have deactivated the account during an "
            "offboarding process. Check the user record's active flag "
            "before assuming the password is the problem; reactivating a "
            "wrongly-deactivated account resolves this immediately.\n\n"
            "## Symptom: Token Expired Mid-Session\n\n"
            "Access tokens expire after a configurable number of minutes. "
            "If a user reports being logged out unexpectedly while idle, "
            "this is expected behavior, not a bug; simply ask them to log "
            "in again.\n\n"
            "## Symptom: Clock Skew\n\n"
            "If the client or server clock is significantly wrong, token "
            "validation can fail even with a valid token, because expiry "
            "checks compare timestamps. Confirm the server's system clock "
            "is synchronized before escalating a reported authentication "
            "bug.\n\n"
            "## Escalation\n\n"
            "If none of the above resolves the issue, capture the "
            "timestamp of the failed attempt and escalate to an "
            "administrator rather than guessing further, since repeated "
            "failed attempts should never be logged with the attempted "
            "password."
        ),
    },
    {
        "title": "Production Deployment Checklist",
        "category": "Production Support",
        "status": ArticleStatus.PUBLISHED,
        "tags": ["deployment", "production", "checklist"],
        "creator_email": "admin@knowflow.local",
        "publisher_email": "admin@knowflow.local",
        "content": (
            "## Overview\n\n"
            "Use this checklist before promoting a new backend or frontend "
            "build to the production environment. Skipping a step here has "
            "caused incidents in the past, so do not shortcut it under time "
            "pressure.\n\n"
            "## Before Deployment\n\n"
            "Confirm the full automated test suite passed on the exact "
            "commit being deployed, not an earlier one. Confirm the "
            "environment configuration file for production has been "
            "reviewed for the current release, including the CORS allowed "
            "origin and token expiry settings. Confirm a recent database "
            "backup exists and its restore procedure has been tested "
            "within the last quarter.\n\n"
            "## During Deployment\n\n"
            "Deploy the backend first and confirm its health endpoint "
            "reports a connected database before deploying the frontend, "
            "since the frontend depends on the backend being reachable. "
            "Watch the application logs during the rollout window for any "
            "unexpected error spikes.\n\n"
            "## After Deployment\n\n"
            "Manually verify login, article listing, and the knowledge "
            "agent question flow end-to-end using a non-privileged test "
            "account. Compare response times against the previous release "
            "to catch unexpected regressions early.\n\n"
            "## Rollback Plan\n\n"
            "Keep the previous release's build artifacts available until "
            "the new release has been stable for at least one full "
            "business day. Document the rollback command in advance so it "
            "can be executed without improvisation during an incident."
        ),
    },
    {
        "title": "Code Review Best Practices",
        "category": "Best Practices",
        "status": ArticleStatus.DRAFT,
        "tags": ["best-practices", "code-review"],
        "creator_email": "editor@knowflow.local",
        "content": (
            "## Overview\n\n"
            "This draft collects conventions the team is adopting for code "
            "review. It is still being refined and should not be treated "
            "as final guidance yet.\n\n"
            "## Keep Reviews Small\n\n"
            "Prefer several small pull requests over one large one. A "
            "reviewer can give meaningful feedback on a 200-line change far "
            "more reliably than on a 2000-line change, and small changes "
            "are easier to revert if something goes wrong.\n\n"
            "## Explain the Why, Not Just the What\n\n"
            "A good pull request description explains why a change is "
            "needed, not only what was changed; the diff already shows "
            "what changed. Link to the relevant requirement or bug report "
            "whenever one exists.\n\n"
            "## Be Specific in Feedback\n\n"
            "Instead of saying a function looks wrong, point to the exact "
            "line and explain the concern, ideally with a suggested "
            "alternative. Reviewers should distinguish between a blocking "
            "concern and a stylistic preference.\n\n"
            "## Respond to Feedback Promptly\n\n"
            "Authors should address review comments within one business "
            "day where possible, either with a code change or a clear "
            "explanation of why the current approach was chosen. Leaving "
            "review threads unresolved for multiple days stalls the whole "
            "team.\n\n"
            "## Open Questions\n\n"
            "The team has not yet agreed on a required minimum number of "
            "reviewers per pull request; this section will be updated once "
            "that discussion concludes."
        ),
    },
    {
        "title": "Frequently Asked Questions About Account Access",
        "category": "FAQs",
        "status": ArticleStatus.ARCHIVED,
        "tags": ["faq", "account", "access"],
        "creator_email": "admin@knowflow.local",
        "publisher_email": "admin@knowflow.local",
        "archiver_email": "admin@knowflow.local",
        "content": (
            "## Overview\n\n"
            "This FAQ answers older questions about account access under "
            "the previous role model. It has been archived because the "
            "role model described here no longer matches the current "
            "three-role system; see the current authentication "
            "documentation instead.\n\n"
            "## Why was my request for a fourth role denied?\n\n"
            "The platform intentionally supports exactly three roles: "
            "ADMIN, EDITOR, and VIEWER. Earlier plans for a fourth "
            "'reviewer' role were dropped to keep authorization logic "
            "simple and auditable.\n\n"
            "## Can a VIEWER see draft articles?\n\n"
            "No. VIEWER accounts only ever see published articles. "
            "Attempting to open a draft article directly by its link "
            "returns a not-found response rather than a permission-denied "
            "response, so that the existence of unpublished content is not "
            "revealed.\n\n"
            "## Can an EDITOR delete a category?\n\n"
            "No. Category management, including deactivation, is "
            "restricted to ADMIN accounts. An EDITOR can still assign "
            "articles to any active category.\n\n"
            "## Why is this article archived instead of deleted?\n\n"
            "Archiving preserves the historical record and keeps version "
            "history intact, which a hard delete would break. This is "
            "consistent with how the platform treats articles in general."
        ),
    },
]


def _get_or_create_user(db, email: str, name: str, role: UserRole, password: str) -> User:
    user = db.query(User).filter_by(email=email).first()
    if user is not None:
        return user
    user = User(email=email, name=name, role=role, password_hash=_hash_password(password))
    db.add(user)
    db.flush()
    return user


def _get_or_create_category(db, name: str, description: str) -> Category:
    category = db.query(Category).filter_by(name=name).first()
    if category is not None:
        return category
    category = Category(name=name, description=description)
    db.add(category)
    db.flush()
    return category


def _get_or_create_tags(db, raw_names: list[str]) -> list[Tag]:
    tags = []
    for name in normalize_tag_names(raw_names):
        tag = db.query(Tag).filter_by(name=name).first()
        if tag is None:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


def seed(session=None) -> None:
    """Populate demo data. Pass `session` to seed an isolated test database
    instead of the real configured one (used by test_seed_is_idempotent)."""
    db = session if session is not None else SessionLocal()
    try:
        users_by_email = {
            u["email"]: _get_or_create_user(db, u["email"], u["name"], u["role"], u["password"])
            for u in DEMO_USERS
        }
        categories_by_name = {
            c["name"]: _get_or_create_category(db, c["name"], c["description"])
            for c in DEMO_CATEGORIES
        }
        db.commit()

        now = datetime.now(UTC)
        for article_data in DEMO_ARTICLES:
            existing = db.query(Article).filter_by(title=article_data["title"]).first()
            if existing is not None:
                continue

            category = categories_by_name[article_data["category"]]
            creator = users_by_email[article_data["creator_email"]]
            tags = _get_or_create_tags(db, article_data["tags"])

            article = Article(
                title=article_data["title"],
                content=article_data["content"],
                status=article_data["status"],
                category_id=category.id,
                created_by=creator.id,
                updated_by=creator.id,
                tags=tags,
            )

            publisher_email = article_data.get("publisher_email")
            if publisher_email:
                publisher = users_by_email[publisher_email]
                article.published_by = publisher.id
                article.published_at = now - timedelta(days=7)

            archiver_email = article_data.get("archiver_email")
            if archiver_email:
                archiver = users_by_email[archiver_email]
                article.archived_by = archiver.id
                article.archived_at = now - timedelta(days=1)

            db.add(article)

        db.commit()
    finally:
        if session is None:
            db.close()


if __name__ == "__main__":
    init_db()
    seed()
    print("Seed complete.")
