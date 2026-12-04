"""Knowledge Agent request/response schemas (design/api-design.md §6, FR-038..FR-043)."""

from pydantic import BaseModel, field_validator


class AskRequest(BaseModel):
    question: str

    @field_validator("question")
    @classmethod
    def _must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question must not be empty.")
        return value


class SourceItem(BaseModel):
    article_id: int
    title: str
    excerpt: str
    relevance_score: float
    url: str


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceItem]
    grounded: bool
