from __future__ import annotations

import os
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta

from intelligence_collector.models import Item
from intelligence_collector.utils.http import fetch_json, fetch_text
from intelligence_collector.utils.query import pubmed_query


def fetch(query: str, *, days: int = 7, limit: int = 8) -> list[Item]:
    params = {
        "db": "pubmed",
        "retmode": "json",
        "retmax": str(limit),
        "sort": "pub+date",
        "term": pubmed_query(query),
        "tool": "intelligence_collector",
    }
    email = os.getenv("NCBI_EMAIL")
    api_key = os.getenv("NCBI_API_KEY")
    if email:
        params["email"] = email
    if api_key:
        params["api_key"] = api_key

    search_url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
        + urllib.parse.urlencode(params)
    )
    payload = fetch_json(search_url)
    ids = payload.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []

    fetch_params = {
        "db": "pubmed",
        "retmode": "xml",
        "id": ",".join(ids),
        "tool": "intelligence_collector",
    }
    if email:
        fetch_params["email"] = email
    if api_key:
        fetch_params["api_key"] = api_key

    details_url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        + urllib.parse.urlencode(fetch_params)
    )
    xml_text = fetch_text(details_url)
    return _parse_articles(xml_text, query=query, days=days, limit=limit)


def _parse_articles(xml_text: str, *, query: str, days: int, limit: int) -> list[Item]:
    root = ET.fromstring(xml_text)
    cutoff = datetime.now(UTC) - timedelta(days=days)
    items: list[Item] = []
    for article in root.findall(".//PubmedArticle"):
        pmid = _text(article.find(".//PMID"))
        title = _iter_text(article.find(".//ArticleTitle"))
        abstract = " ".join(
            part.strip()
            for part in (_iter_text(node) for node in article.findall(".//Abstract/AbstractText"))
            if part.strip()
        )
        journal = _text(article.find(".//Journal/Title")) or "PubMed"
        published_at = _parse_pubmed_date(article)
        if published_at < cutoff:
            continue
        authors = []
        for author in article.findall(".//Author"):
            collective = _text(author.find("CollectiveName"))
            if collective:
                authors.append(collective)
                continue
            last_name = _text(author.find("LastName"))
            fore_name = _text(author.find("ForeName"))
            full_name = " ".join(part for part in [fore_name, last_name] if part)
            if full_name:
                authors.append(full_name)
        items.append(
            Item(
                item_type="paper",
                source_name=journal,
                title=title,
                url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                published_at=published_at,
                raw_query=query,
                authors=authors,
                abstract_or_snippet=abstract,
                source_id=f"pubmed-{pmid}",
            )
        )
        if len(items) >= limit:
            break
    return items


def _parse_pubmed_date(article: ET.Element) -> datetime:
    candidates = [
        article.find(".//Article/ArticleDate"),
        article.find(".//JournalIssue/PubDate"),
        article.find(".//PubMedPubDate[@PubStatus='pubmed']"),
    ]
    for candidate in candidates:
        parsed = _element_to_datetime(candidate)
        if parsed is not None:
            return parsed
    return datetime.now(UTC)


def _element_to_datetime(node: ET.Element | None) -> datetime | None:
    if node is None:
        return None
    year = _text(node.find("Year"))
    month = _text(node.find("Month")) or "1"
    day = _text(node.find("Day")) or "1"
    if not year:
        return None
    month_value = _month_to_number(month)
    try:
        return datetime(int(year), month_value, int(day), tzinfo=UTC)
    except ValueError:
        return None


def _month_to_number(value: str) -> int:
    value = value.strip()
    if value.isdigit():
        return max(1, min(12, int(value)))
    mapping = {
        "jan": 1,
        "feb": 2,
        "mar": 3,
        "apr": 4,
        "may": 5,
        "jun": 6,
        "jul": 7,
        "aug": 8,
        "sep": 9,
        "oct": 10,
        "nov": 11,
        "dec": 12,
    }
    return mapping.get(value[:3].lower(), 1)


def _text(node: ET.Element | None) -> str:
    if node is None or node.text is None:
        return ""
    return node.text.strip()


def _iter_text(node: ET.Element | None) -> str:
    if node is None:
        return ""
    return " ".join(text.strip() for text in node.itertext() if text.strip())
