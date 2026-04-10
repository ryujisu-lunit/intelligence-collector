from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


ItemType = Literal["paper", "news"]


@dataclass(slots=True)
class Item:
    item_type: ItemType
    source_name: str
    title: str
    url: str
    published_at: datetime
    raw_query: str
    authors: list[str] = field(default_factory=list)
    abstract_or_snippet: str = ""
    source_id: str = ""
    summary: str = ""
    summary_ko: str = ""
    why_it_matters: str = ""
    why_it_matters_ko: str = ""
    canonical_key: str = ""
    similarity_score: float = 0.0


@dataclass(slots=True)
class RunResult:
    run_id: str
    query: str
    generated_at: datetime
    papers: list[Item]
    news: list[Item]
