"""Knowledge Agent orchestration: validate, retrieve, compose a grounded or
no-information response (design/ai-retrieval-design.md §2, AI-001..AI-010).
"""

import logging
import time

from sqlalchemy.orm import Session

from app.schemas.agent import AskResponse, SourceItem
from app.services.retrieval_service import retrieval_service

logger = logging.getLogger(__name__)

NO_INFORMATION_MESSAGE = "I could not find this information in the published knowledge base."


def ask(db: Session, question: str) -> AskResponse:
    start = time.monotonic()
    retrieval_service.refresh_index(db)
    chunks = retrieval_service.search_published_articles(question.strip(), top_k=3)
    elapsed_ms = int((time.monotonic() - start) * 1000)
    logger.info(
        "agent_ask question_length=%s elapsed_ms=%s results=%s",
        len(question.strip()),
        elapsed_ms,
        len(chunks),
    )

    if not chunks:
        return AskResponse(
            question=question, answer=NO_INFORMATION_MESSAGE, sources=[], grounded=False
        )

    answer = " ".join(chunk.excerpt for chunk in chunks)
    sources = [
        SourceItem(
            article_id=chunk.article_id,
            title=chunk.title,
            excerpt=chunk.excerpt,
            relevance_score=chunk.score,
            url=chunk.url,
        )
        for chunk in chunks
    ]
    return AskResponse(question=question, answer=answer, sources=sources, grounded=True)
