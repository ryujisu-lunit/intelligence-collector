from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta

from intelligence_collector.collectors import arxiv, pubmed, rss
from intelligence_collector.models import Item, RunResult
from intelligence_collector.pipeline.deduplicate import deduplicate_items
from intelligence_collector.pipeline.normalize import normalize_items
from intelligence_collector.pipeline.summarize import summarize_items
from intelligence_collector.settings import DEFAULT_DAYS


def run_search(
    query: str,
    *,
    days: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    max_papers: int,
    max_news: int,
    feed_urls: list[str] | None = None,
) -> RunResult:
    run_id = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    start_date, end_date = _resolve_date_range(days=days, start_date=start_date, end_date=end_date)
    lookback_days = max(1, (date.today() - start_date).days + 1)

    paper_items: list[Item] = []
    paper_items.extend(_safe_collect(pubmed.fetch, query, days=lookback_days, limit=max_papers * 3))
    paper_items.extend(_safe_collect(arxiv.fetch, query, days=lookback_days, limit=max_papers * 3))
    papers = normalize_items(paper_items)
    papers = _filter_date_range(papers, start_date=start_date, end_date=end_date)
    papers = deduplicate_items(papers)
    papers = summarize_items(papers)[:max_papers]

    news_items = _safe_collect(
        rss.fetch,
        query,
        days=lookback_days,
        limit=max_news * 3,
        feed_urls=feed_urls,
    )
    news = normalize_items(news_items)
    news = _filter_date_range(news, start_date=start_date, end_date=end_date)
    news = deduplicate_items(news)
    news = summarize_items(news)[:max_news]

    return RunResult(
        run_id=run_id,
        query=query,
        generated_at=datetime.now(),
        papers=papers,
        news=news,
    )


def _resolve_date_range(*, days: int | None, start_date: date | None, end_date: date | None) -> tuple[date, date]:
    today = date.today()
    resolved_end = end_date or today
    if start_date is None:
        offset = (days or DEFAULT_DAYS) - 1
        resolved_start = resolved_end - timedelta(days=max(offset, 0))
    else:
        resolved_start = start_date
    if resolved_start > resolved_end:
        resolved_start, resolved_end = resolved_end, resolved_start
    return resolved_start, resolved_end


def _filter_date_range(items: list[Item], *, start_date: date, end_date: date) -> list[Item]:
    start_dt = datetime.combine(start_date, time.min, tzinfo=UTC)
    end_dt = datetime.combine(end_date, time.max, tzinfo=UTC)
    return [item for item in items if start_dt <= item.published_at.astimezone(UTC) <= end_dt]


def _safe_collect(collector, query: str, **kwargs) -> list[Item]:
    try:
        return collector(query, **kwargs)
    except Exception:
        return []
