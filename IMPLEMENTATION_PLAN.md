# Intelligence Collector Implementation Plan

## 1. Recommended Build Order

Build the project in the following order:

1. Define output contract
2. Implement paper and news collectors
3. Normalize and store metadata
4. Add similarity-based deduplication
5. Add summarization
6. Generate Markdown and PDF outputs
7. Add manual trigger interface

This order reduces risk because the hardest product question is not collection itself, but whether the final output is actually useful for PM review.

## 2. MVP Architecture

### Core Flow

`manual trigger -> fetch -> normalize -> deduplicate -> summarize -> export markdown/pdf -> upload to NotebookLM manually`

### Suggested Components

- `collectors/`
  - `pubmed.py`
  - `arxiv.py`
  - `rss.py`
  - `crawler.py`
- `pipeline/`
  - `normalize.py`
  - `deduplicate.py`
  - `summarize.py`
  - `export_pdf.py`
- `storage/`
  - `models.py`
  - `repository.py`
- `interfaces/`
  - `cli.py`
- `outputs/`
  - run artifacts

## 3. Recommended Tech Choices

- Language: Python
- App framework: start with CLI, optionally add FastAPI later
- Storage: PostgreSQL or SQLite for MVP
- Fetching: `httpx` or `requests`
- Parsing: `feedparser`, `beautifulsoup4`
- Similarity: `rapidfuzz` and embeddings later if needed
- PDF generation:
  - simple path: Markdown -> HTML -> PDF
  - likely tools: `WeasyPrint` or `wkhtmltopdf`
- Summarization: OpenAI API or equivalent LLM

For speed, SQLite is enough for the first working version unless multi-user operation is required immediately.

## 4. Proposed Data Model

### `runs`

- `id`
- `created_at`
- `query_text`
- `source_scope`
- `date_range`
- `status`

### `items`

- `id`
- `run_id`
- `item_type` (`paper` or `news`)
- `source_name`
- `title`
- `authors`
- `published_at`
- `url`
- `abstract_or_snippet`
- `raw_query`
- `canonical_key`
- `similarity_group`
- `relevance_score`

### `summaries`

- `id`
- `item_id`
- `summary_type`
- `summary_text`
- `why_it_matters`
- `created_at`

## 5. Paper Summary Template

Use a stable structure such as:

- Title
- Source / Published date
- Why this matters
- Background
- What was done
- Key findings
- Product implication
- Cautions / limitations

The key test is whether a PM can decide in less than a minute if the paper deserves deeper reading.

## 6. News Summary Template

Use a very compact structure:

- 3 to 4 sentence summary
- one explicit "why this matters" sentence

This prevents news output from becoming too long and keeps attention on signal rather than detail.

## 7. Deduplication Strategy

Use two layers:

1. Exact match
- normalized title
- URL

2. Near-duplicate match
- title similarity
- title + abstract/snippet similarity

Initial recommendation:

- exact duplicate if normalized title or URL matches
- near-duplicate if text similarity exceeds a configurable threshold

Start simple with `rapidfuzz`; only move to embeddings if the false-positive/false-negative rate is too high.

## 8. NotebookLM Workflow

NotebookLM is the primary review surface, so design outputs for that workflow.

Recommended MVP process:

1. Run manual collection job
2. Produce a timestamped Markdown digest
3. Convert digest to PDF
4. Upload PDF and optionally source PDFs/links into NotebookLM
5. Use NotebookLM for follow-up Q&A and synthesis

This avoids premature effort on direct integration before proving the quality of the summary artifact.

## 9. Delivery Artifact Structure

For each run:

- `/outputs/YYYY-MM-DD_HHMM/run.json`
- `/outputs/YYYY-MM-DD_HHMM/digest.md`
- `/outputs/YYYY-MM-DD_HHMM/digest.pdf`

Optional later:

- `/outputs/YYYY-MM-DD_HHMM/sources.csv`

## 10. Development Phases

### Phase 1: Working Prototype

- define schemas and report templates
- implement PubMed and arXiv collection
- implement RSS ingestion
- store metadata in SQLite
- generate Markdown report without LLM

### Phase 2: Intelligence Layer

- add relevance filtering
- add LLM summaries
- add similarity-based deduplication
- add concise PM-oriented report formatting

### Phase 3: NotebookLM-ready Packaging

- generate polished PDF output
- improve sectioning and readability
- add source appendix and links

### Phase 4: Controlled Crawling

- add crawler support for selected important news domains
- add source-specific parsers only where RSS is insufficient

## 11. Immediate Next Steps

Recommended next work items:

1. Lock the output format for `digest.md` and `digest.pdf`
2. Decide the first 5 to 10 news sources to support
3. Define the manual trigger interface
4. Create the project scaffold
5. Build one end-to-end run with mock summaries first

## 12. What To Build First

If we start implementation now, the best first milestone is:

"Given a keyword query, generate a single NotebookLM-ready PDF containing the latest papers and RSS news metadata in a clean review format."

That milestone validates the product value before more complex work like crawling quality, UI, or automation.
