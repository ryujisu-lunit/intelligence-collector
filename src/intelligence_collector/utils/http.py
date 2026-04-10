from __future__ import annotations

import json
import ssl
import urllib.request
from typing import Any

import certifi

from intelligence_collector.settings import USER_AGENT


def build_ssl_context() -> ssl.SSLContext:
    return ssl.create_default_context(cafile=certifi.where())


def fetch_text(url: str, *, timeout: int = 10) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, context=build_ssl_context(), timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def fetch_json(url: str, *, timeout: int = 10) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, context=build_ssl_context(), timeout=timeout) as response:
        return json.load(response)
