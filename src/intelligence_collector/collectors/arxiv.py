from __future__ import annotations

import urllib.parse
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta

from intelligence_collector.models import Item
from intelligence_collector.utils.http import fetch_text
from intelligence_collector.utils.query import arxiv_query

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def fetch(query: str, *, days: int = 7, limit: int = 8) -> list[Item]:
    params = {
        "search_query": arxiv_query(query),
        "start": "0",
        "max_results": str(limit),
        "sortBy": "lastUpdatedDate",
        "sortOrder": "descending",
    }
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    xml_text = fetch_text(url)
    root = ET.fromstring(xml_text)
    cutoff = datetime.now(UTC) - timedelta(days=days)
    items: list[Item] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        published_at = _parse_datetime(_text(entry.find("atom:published", ATOM_NS)))
        if published_at < cutoff:
            continue
        authors = [_text(node) for node in entry.findall("atom:author/atom:name", ATOM_NS)]
        title = _collapse_whitespace(_text(entry.find("atom:title", ATOM_NS)))
        summary = _collapse_whitespace(_text(entry.find("atom:summary", ATOM_NS)))
        link = _preferred_link(entry)
        identifier = _text(entry.find("atom:id", ATOM_NS)).rsplit("/", 1)[-1]
        items.append(
            Item(
                item_type="paper",
                source_name="arXiv",
                title=title,
                url=link,
                published_at=published_at,
                raw_query=query,
                authors=authors,
                abstract_or_snippet=summary,
                source_id=f"arxiv-{identifier}",
            )
        )
    return items


def _preferred_link(entry: ET.Element) -> str:
    for link in entry.findall("atom:link", ATOM_NS):
        if link.attrib.get("rel") == "alternate":
            return link.attrib.get("href", "")
    return _text(entry.find("atom:id", ATOM_NS))


def _parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def _text(node: ET.Element | None) -> str:
    if node is None or node.text is None:
        return ""
    return node.text.strip()


def _collapse_whitespace(text: str) -> str:
    return " ".join(text.split())
