from __future__ import annotations

import argparse
from pathlib import Path

from intelligence_collector.pipeline.export import export_run
from intelligence_collector.services.search import run_search
from intelligence_collector.settings import DEFAULT_DAYS, DEFAULT_MAX_NEWS, DEFAULT_MAX_PAPERS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate a NotebookLM-ready intelligence digest."
    )
    parser.add_argument("--query", required=True, help="Keyword or Boolean query.")
    parser.add_argument("--days", type=int, default=DEFAULT_DAYS, help="How many recent days to search.")
    parser.add_argument("--max-papers", type=int, default=DEFAULT_MAX_PAPERS, help="Maximum number of paper cards.")
    parser.add_argument("--max-news", type=int, default=DEFAULT_MAX_NEWS, help="Maximum number of news cards.")
    parser.add_argument(
        "--rss-feed",
        action="append",
        default=None,
        help="Optional RSS feed URL. Repeat to add more feeds.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Base output directory for generated run artifacts.",
    )
    return parser


def run(query: str, output_dir: str, *, days: int, max_papers: int, max_news: int, rss_feeds: list[str] | None) -> Path:
    result = run_search(
        query,
        days=days,
        max_papers=max_papers,
        max_news=max_news,
        feed_urls=rss_feeds,
    )
    destination = Path(output_dir) / result.run_id
    export_run(result, destination)
    return destination


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    destination = run(
        query=args.query,
        output_dir=args.output_dir,
        days=args.days,
        max_papers=args.max_papers,
        max_news=args.max_news,
        rss_feeds=args.rss_feed,
    )
    print(f"Digest generated in: {destination}")


if __name__ == "__main__":
    main()
