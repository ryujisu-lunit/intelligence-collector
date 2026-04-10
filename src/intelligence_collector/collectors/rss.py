from __future__ import annotations

import email.utils
import re
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from html import unescape
from urllib.parse import urljoin

from intelligence_collector.collectors.crawler import extract_snippet
from intelligence_collector.models import Item
from intelligence_collector.settings import DEFAULT_RSS_FEEDS
from intelligence_collector.utils.http import fetch_text
from intelligence_collector.utils.query import matches_query, natural_query_terms, split_boolean_query


def fetch(
    query: str,
    *,
    days: int = 7,
    limit: int = 8,
    feed_urls: list[str] | None = None,
) -> list[Item]:
    feeds = _resolve_feeds(feed_urls)
    cutoff = datetime.now(UTC) - timedelta(days=days)
    items: list[Item] = []
    natural_terms = natural_query_terms(query)
    uses_boolean = any(token in {"AND", "OR", "(", ")"} for token in split_boolean_query(query))

    for source_name, feed_url in feeds:
        try:
            xml_text = fetch_text(feed_url)
            feed_items = _parse_feed(xml_text, source_name=source_name, feed_url=feed_url)
        except Exception:
            continue
        for item in feed_items:
            if item.published_at < cutoff:
                continue
            if not matches_query(f"{item.title} {item.abstract_or_snippet}", query):
                continue
            if not item.abstract_or_snippet:
                try:
                    item.abstract_or_snippet = extract_snippet(item.url)
                except Exception:
                    pass
            item.raw_query = query
            item.similarity_score = _match_score(
                item,
                query=query,
                uses_boolean=uses_boolean,
                natural_terms=natural_terms,
            )
            items.append(item)
    items.sort(key=lambda item: (item.similarity_score, item.published_at), reverse=True)
    return items[:limit]


def _resolve_feeds(feed_urls: list[str] | None) -> list[tuple[str, str]]:
    if not feed_urls:
        return list(DEFAULT_RSS_FEEDS)
    return [(url, url) for url in feed_urls]


def _parse_feed(xml_text: str, *, source_name: str, feed_url: str) -> list[Item]:
    root = ET.fromstring(_sanitize_xml(xml_text))
    items: list[Item] = []
    for node in root.iter():
        if _local_name(node.tag) not in {"item", "entry"}:
            continue
        title = _clean(_child_text(node, "title"))
        link = _extract_link(node, feed_url)
        description = _clean(
            _child_text(node, "description")
            or _child_text(node, "summary")
            or _child_text(node, "content")
        )
        published_raw = (
            _child_text(node, "pubDate")
            or _child_text(node, "published")
            or _child_text(node, "updated")
        )
        items.append(
            Item(
                item_type="news",
                source_name=source_name,
                title=title,
                url=link,
                published_at=_parse_date(published_raw),
                raw_query="",
                abstract_or_snippet=description,
                source_id=link or title,
            )
        )
    return items


def _sanitize_xml(xml_text: str) -> str:
    return xml_text.replace("<atom:", "<atom_").replace("</atom:", "</atom_")


def _child_text(node: ET.Element, local_name: str) -> str:
    for child in node:
        if _local_name(child.tag) == local_name:
            text = "".join(part for part in child.itertext()).strip()
            if text:
                return text
            href = child.attrib.get("href")
            if href:
                return href.strip()
    return ""


def _extract_link(node: ET.Element, feed_url: str) -> str:
    for child in node:
        if _local_name(child.tag) != "link":
            continue
        href = child.attrib.get("href") or (child.text or "")
        if href:
            return urljoin(feed_url, href.strip())
    return feed_url


def _parse_date(value: str) -> datetime:
    if not value:
        return datetime.now(UTC)
    try:
        parsed = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError):
        parsed = None
    if parsed is not None:
        return parsed.astimezone(UTC)
    for fmt in ("%b %d, %Y %I:%M%p", "%b %d, %Y %I:%M %p"):
        try:
            return datetime.strptime(value, fmt).replace(tzinfo=UTC)
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        return datetime.now(UTC)


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _clean(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value)
    text = unescape(text)
    return " ".join(text.split())


def _match_score(
    item: Item,
    *,
    query: str,
    uses_boolean: bool,
    natural_terms: list[str],
) -> float:
    haystack = f"{item.title} {item.abstract_or_snippet}".lower()
    if uses_boolean:
        return 1.0
    if not natural_terms:
        return 1.0
    matched = sum(1 for term in natural_terms if term in haystack)
    title_hits = sum(1 for term in natural_terms if term in item.title.lower())
    return matched + (title_hits * 0.25)
