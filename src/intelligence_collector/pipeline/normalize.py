from __future__ import annotations

import re

from intelligence_collector.models import Item


def normalize_items(items: list[Item]) -> list[Item]:
    normalized: list[Item] = []
    for item in items:
        title = re.sub(r"\s+", " ", item.title).strip()
        canonical = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        normalized.append(
            Item(
                item_type=item.item_type,
                source_name=item.source_name,
                title=title,
                url=item.url.strip(),
                published_at=item.published_at,
                raw_query=item.raw_query.strip(),
                authors=item.authors,
                abstract_or_snippet=item.abstract_or_snippet.strip(),
                source_id=item.source_id,
                summary=item.summary,
                why_it_matters=item.why_it_matters,
                canonical_key=canonical,
                similarity_score=item.similarity_score,
            )
        )
    return normalized
