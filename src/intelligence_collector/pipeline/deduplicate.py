from __future__ import annotations

from difflib import SequenceMatcher

from intelligence_collector.models import Item


def _similarity(left: str, right: str) -> float:
    return SequenceMatcher(None, left.lower(), right.lower()).ratio()


def deduplicate_items(items: list[Item], threshold: float = 0.94) -> list[Item]:
    deduplicated: list[Item] = []
    for candidate in items:
        duplicate_found = False
        for existing in deduplicated:
            title_similarity = _similarity(candidate.title, existing.title)
            text_similarity = _similarity(
                f"{candidate.title} {candidate.abstract_or_snippet}",
                f"{existing.title} {existing.abstract_or_snippet}",
            )
            if (
                candidate.url == existing.url
                or candidate.canonical_key == existing.canonical_key
                or max(title_similarity, text_similarity) >= threshold
            ):
                duplicate_found = True
                break
        if not duplicate_found:
            deduplicated.append(candidate)
    return deduplicated
