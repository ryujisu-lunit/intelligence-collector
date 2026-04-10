from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator

from intelligence_collector.models import Item
from intelligence_collector.services.search import run_search
from intelligence_collector.settings import DEFAULT_MAX_NEWS, DEFAULT_MAX_PAPERS

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = Path(__file__).resolve().parents[3]
PACKAGE_STATIC_DIR = BASE_DIR / "static"
PUBLIC_DIR = PROJECT_ROOT / "public"
PUBLIC_STATIC_DIR = PUBLIC_DIR / "static"
STATIC_DIR = PUBLIC_STATIC_DIR if PUBLIC_STATIC_DIR.exists() else PACKAGE_STATIC_DIR
INDEX_FILE = PUBLIC_DIR / "index.html" if (PUBLIC_DIR / "index.html").exists() else PACKAGE_STATIC_DIR / "index.html"
DETAIL_FILE = PUBLIC_DIR / "detail.html" if (PUBLIC_DIR / "detail.html").exists() else PACKAGE_STATIC_DIR / "detail.html"
RESULT_CACHE: dict[str, dict[str, Any]] = {}

app = FastAPI(title="Intelligence Collector")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class SearchRequest(BaseModel):
    query: str = Field(min_length=2)
    start_date: date | None = None
    end_date: date | None = None
    max_papers: int = Field(default=DEFAULT_MAX_PAPERS, ge=1, le=20)
    max_news: int = Field(default=DEFAULT_MAX_NEWS, ge=1, le=20)

    @model_validator(mode="after")
    def validate_date_range(self) -> "SearchRequest":
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date must be on or before end_date")
        return self


@app.get("/")
def index() -> FileResponse:
    return FileResponse(INDEX_FILE)


@app.get("/detail/{item_id}")
def detail_page(item_id: str) -> FileResponse:
    return FileResponse(DETAIL_FILE)


@app.post("/api/search")
def search(payload: SearchRequest) -> dict[str, Any]:
    result = run_search(
        payload.query,
        start_date=payload.start_date,
        end_date=payload.end_date,
        max_papers=payload.max_papers,
        max_news=payload.max_news,
    )
    papers = [_store_item(item) for item in result.papers]
    news = [_store_item(item) for item in result.news]
    return {
        "run_id": result.run_id,
        "generated_at": result.generated_at.isoformat(timespec="minutes"),
        "query": result.query,
        "start_date": payload.start_date.isoformat() if payload.start_date else None,
        "end_date": payload.end_date.isoformat() if payload.end_date else None,
        "papers": papers,
        "news": news,
    }


@app.get("/api/items/{item_id}")
def get_item(item_id: str) -> dict[str, Any]:
    item = RESULT_CACHE.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


def _store_item(item: Item) -> dict[str, Any]:
    item_id = uuid4().hex
    payload = {
        "id": item_id,
        "type": item.item_type,
        "title": item.title,
        "source": item.source_name,
        "published_at": item.published_at.date().isoformat(),
        "authors": item.authors,
        "url": item.url,
        "card_message": _card_message(item),
        "summary": item.summary,
        "summary_ko": item.summary_ko,
        "why_it_matters": item.why_it_matters,
        "why_it_matters_ko": item.why_it_matters_ko,
        "abstract_or_snippet": item.abstract_or_snippet,
        "query": item.raw_query,
    }
    RESULT_CACHE[item_id] = payload
    return payload


def _card_message(item: Item) -> str:
    text = item.summary_ko or item.summary or item.why_it_matters or item.abstract_or_snippet
    compact = " ".join(text.split()).strip()
    if not compact:
        return ""
    for separator in [". ", "! ", "? ", "다. ", "요. "]:
        if separator in compact:
            sentence = compact.split(separator, 1)[0].strip()
            if separator.strip():
                suffix = separator.strip()[0]
                if suffix in {".", "!", "?"}:
                    return sentence + suffix
                return sentence + separator.strip()
    return compact[:180] + ("..." if len(compact) > 180 else "")


def main() -> None:
    import uvicorn

    uvicorn.run(
        "intelligence_collector.interfaces.web:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    main()
