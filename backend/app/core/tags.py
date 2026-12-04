"""Tag-name normalization shared by seed data and later the article service
(design/database-design.md §2.4: trim, lowercase, reject empty, dedupe)."""


def normalize_tag_name(raw: str) -> str | None:
    cleaned = raw.strip().lower()
    return cleaned or None


def normalize_tag_names(raw_names: list[str]) -> list[str]:
    seen: set[str] = set()
    normalized: list[str] = []
    for raw in raw_names:
        name = normalize_tag_name(raw)
        if name and name not in seen:
            seen.add(name)
            normalized.append(name)
    return normalized
