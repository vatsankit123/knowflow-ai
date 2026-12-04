"""Local TF-IDF retrieval backend (design/ai-retrieval-design.md §3-5, ADR-003).

`RetrievalService` is a provider-independent interface: a future
embedding-based backend can implement the same three methods without
changing `agent_service` or the API contract.

`refresh_index()` takes the caller's `Session` rather than owning its own
engine/session factory, so it always reads through whichever database the
current request (or test) is using (SEC-009 test isolation).
"""

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.article import Article
from app.models.enums import ArticleStatus

MAX_CHUNK_SIZE = 1000


@dataclass
class RetrievedChunk:
    article_id: int
    title: str
    excerpt: str
    score: float
    url: str


class RetrievalService(ABC):
    @abstractmethod
    def index_published_articles(self, articles: list[Article]) -> None: ...

    @abstractmethod
    def search_published_articles(self, question: str, top_k: int = 3) -> list[RetrievedChunk]: ...

    @abstractmethod
    def refresh_index(self, db: Session) -> None: ...


def _split_into_sections(content: str) -> list[str]:
    """Split on blank lines and markdown-style headings (approved chunking heuristic)."""
    raw_parts = re.split(r"\n\s*\n|\n(?=#{1,6}\s)", content)
    parts = [part.strip() for part in raw_parts if part.strip()]
    return parts or ([content.strip()] if content.strip() else [])


def chunk_content(content: str) -> list[str]:
    """Group sections into ~500-1000 character chunks (design/ai-retrieval-design.md §4.2)."""
    sections = _split_into_sections(content)
    chunks: list[str] = []
    current = ""
    for section in sections:
        candidate = f"{current}\n\n{section}" if current else section
        if len(candidate) <= MAX_CHUNK_SIZE:
            current = candidate
            continue
        if current:
            chunks.append(current)
        current = section
        while len(current) > MAX_CHUNK_SIZE:
            chunks.append(current[:MAX_CHUNK_SIZE])
            current = current[MAX_CHUNK_SIZE:]
    if current:
        chunks.append(current)
    return chunks


class TfidfRetrievalService(RetrievalService):
    """Default retrieval backend: TF-IDF + cosine similarity (ADR-003)."""

    def __init__(self) -> None:
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        self._chunk_meta: list[dict] = []

    def index_published_articles(self, articles: list[Article]) -> None:
        chunk_texts: list[str] = []
        chunk_meta: list[dict] = []
        for article in articles:
            for chunk in chunk_content(article.content):
                chunk_texts.append(f"{article.title}\n\n{chunk}")
                chunk_meta.append(
                    {"article_id": article.id, "title": article.title, "excerpt": chunk}
                )

        if not chunk_texts:
            self._vectorizer = None
            self._matrix = None
            self._chunk_meta = []
            return

        vectorizer = TfidfVectorizer(stop_words="english")
        self._matrix = vectorizer.fit_transform(chunk_texts)
        self._vectorizer = vectorizer
        self._chunk_meta = chunk_meta

    def refresh_index(self, db: Session) -> None:
        articles = (
            db.query(Article)
            .filter(Article.status == ArticleStatus.PUBLISHED, Article.is_deleted.is_(False))
            .all()
        )
        self.index_published_articles(articles)

    def search_published_articles(self, question: str, top_k: int = 3) -> list[RetrievedChunk]:
        if self._vectorizer is None or self._matrix is None:
            return []

        question_vec = self._vectorizer.transform([question])
        scores = cosine_similarity(question_vec, self._matrix)[0]

        best_per_article: dict[int, RetrievedChunk] = {}
        for score, meta in zip(scores, self._chunk_meta, strict=True):
            if score < settings.AI_SIMILARITY_THRESHOLD:
                continue
            candidate = RetrievedChunk(
                article_id=meta["article_id"],
                title=meta["title"],
                excerpt=meta["excerpt"],
                score=float(score),
                url=f"/articles/{meta['article_id']}",
            )
            existing = best_per_article.get(candidate.article_id)
            if existing is None or candidate.score > existing.score:
                best_per_article[candidate.article_id] = candidate

        ranked = sorted(best_per_article.values(), key=lambda c: c.score, reverse=True)
        return ranked[:top_k]


# Process-wide singleton: in-memory index state is rebuilt per refresh_index()
# call (see module docstring) so it is always current for the caller's db.
retrieval_service: RetrievalService = TfidfRetrievalService()
