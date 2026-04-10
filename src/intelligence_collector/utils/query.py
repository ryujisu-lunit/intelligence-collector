from __future__ import annotations

import re

_OPERATOR_RE = re.compile(r"\s*(\(|\)|AND|OR)\s*")
_NATURAL_SPLIT_RE = re.compile(r"\b(?:and|or|&|,|/)\b", re.IGNORECASE)
_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = {"and", "or", "the", "a", "an", "of", "for", "to", "in"}


def split_boolean_query(query: str) -> list[str]:
    parts = [part.strip() for part in _OPERATOR_RE.split(query) if part and part.strip()]
    normalized: list[str] = []
    for part in parts:
        normalized.append(part if part in {"AND", "OR", "(", ")"} else part)
    return normalized


def pubmed_query(query: str) -> str:
    tokens = split_boolean_query(query)
    transformed: list[str] = []
    for token in tokens:
        if token in {"AND", "OR", "(", ")"}:
            transformed.append(token)
        else:
            transformed.append(f'"{token}"[Title/Abstract]')
    return " ".join(transformed)


def arxiv_query(query: str) -> str:
    tokens = split_boolean_query(query)
    transformed: list[str] = []
    for token in tokens:
        if token in {"AND", "OR", "(", ")"}:
            transformed.append(token)
        else:
            transformed.append(f'all:"{token}"')
    return " ".join(transformed)


def matches_query(text: str, query: str) -> bool:
    tokens = split_boolean_query(query)
    if not tokens:
        return True
    if not any(token in {"AND", "OR", "(", ")"} for token in tokens):
        return _matches_natural_query(text, query)
    haystack = _normalize(text)
    index = 0

    def parse_expression() -> bool:
        nonlocal index
        value = parse_term()
        while index < len(tokens) and tokens[index] == "OR":
            index += 1
            value = value or parse_term()
        return value

    def parse_term() -> bool:
        nonlocal index
        value = parse_factor()
        while index < len(tokens) and tokens[index] == "AND":
            index += 1
            value = value and parse_factor()
        return value

    def parse_factor() -> bool:
        nonlocal index
        token = tokens[index]
        if token == "(":
            index += 1
            value = parse_expression()
            if index < len(tokens) and tokens[index] == ")":
                index += 1
            return value
        index += 1
        return _normalize(token) in haystack

    return parse_expression()


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _matches_natural_query(text: str, query: str) -> bool:
    haystack = _normalize(text)
    terms = natural_query_terms(query)
    if not terms:
        return True
    matched_terms = sum(1 for term in terms if term in haystack)
    threshold = 1 if len(terms) <= 2 else 2
    return matched_terms >= threshold


def natural_query_terms(query: str) -> list[str]:
    tokens = [
        token
        for token in _WORD_RE.findall(_normalize(_NATURAL_SPLIT_RE.sub(" ", query)))
        if token not in _STOPWORDS and len(token) > 1
    ]
    deduped: list[str] = []
    for token in tokens:
        if token not in deduped:
            deduped.append(token)
    return deduped
