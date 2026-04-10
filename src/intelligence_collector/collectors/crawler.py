from __future__ import annotations

import re
from html import unescape

from intelligence_collector.utils.http import fetch_text


def extract_snippet(url: str) -> str:
    html = fetch_text(url)
    for pattern in [
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)["\']',
    ]:
        match = re.search(pattern, html, flags=re.IGNORECASE)
        if match:
            return _clean(match.group(1))
    paragraph = re.search(r"<p[^>]*>(.*?)</p>", html, flags=re.IGNORECASE | re.DOTALL)
    if paragraph:
        return _clean(paragraph.group(1))
    return ""


def _clean(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value)
    text = unescape(text)
    return " ".join(text.split())
