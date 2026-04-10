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
STATIC_DIR = BASE_DIR / "static"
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
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/detail/{item_id}")
def detail_page(item_id: str) -> FileResponse:
    return FileResponse(STATIC_DIR / "detail.html")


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
    if item.why_it_matters:
        return item.why_it_matters
    text = item.abstract_or_snippet or item.summary
    return text[:180].strip() + ("..." if len(text) > 180 else "")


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
