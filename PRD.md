# Intelligence Collector PRD

## 1. Product Summary

Intelligence Collector is a lightweight research and news intelligence workflow for product managers working in digital health, radiology, AI imaging, and related domains.

The MVP focuses on helping PMs quickly review newly published papers and selected industry news without manually scanning multiple sources. The first delivery surface is NotebookLM, using curated source materials and generated PDF summaries.

## 2. Target Users

- Product managers in healthcare, digital health, radiology, SaMD, and AI product teams
- Users who need market, clinical, technical, and regulatory signals in a compact daily or on-demand format
- Users similar to the project owner: PMs who need fast context building rather than full academic review

## 3. Problem Statement

Product managers spend too much time manually checking PubMed, arXiv, and healthcare news sources. Important updates are fragmented across sources, and turning raw documents into decision-useful insight requires repeated effort.

## 4. MVP Goal

Enable a PM to manually trigger a workflow that:

- searches papers and news using simple keywords and optional Boolean logic
- collects relevant items from PubMed, arXiv, RSS feeds, and selected web pages
- removes near-duplicate items using similarity-aware deduplication
- generates structured summaries that are quick to scan
- packages the output for NotebookLM-centered review, including PDF summary artifacts

## 5. Non-Goals For MVP

- fully automated daily scheduling
- full web dashboard
- user accounts and permissions
- full-text storage of source content
- podcast/audio output
- advanced personalization or recommendation ranking

## 6. Primary Use Case

As a product manager, I want to run a topic-based intelligence collection job on demand so that I can review the latest papers and news in a single place and decide what matters for product strategy, market awareness, and roadmap decisions.

## 7. Input Requirements

### Search Inputs

- keyword list
- optional Boolean operators: `AND`, `OR`
- source selection:
  - papers
  - news
  - both
- date window:
  - last 24 hours
  - last 7 days
  - custom range later

### Example Queries

- `AI radiology`
- `breast cancer risk`
- `SaMD AND regulation`
- `medical imaging OR foundation model`

## 8. Data Sources

### Papers

- PubMed
- arXiv

### News

- RSS feeds as the primary path
- web crawling/scraping as fallback for selected sources

## 9. Functional Requirements

### Retrieval

- search PubMed and arXiv by user-provided keywords
- search selected news sources via RSS
- support fallback crawling for sources without useful RSS content
- allow manual trigger from CLI or simple API endpoint

### Processing

- normalize collected records into a shared schema
- store metadata only
- compute similarity to detect near-duplicates across repeated runs and across sources
- rank or filter by relevance

### Summarization

- paper summary should be structured for fast PM review
- news summary should be concise, around 3 to 4 sentences
- summaries should surface implications, not just restate the source

### Delivery

- generate a summary PDF for each run
- organize outputs so they can be uploaded into NotebookLM
- keep source links and metadata attached to each item

## 10. Summary Format

### Paper Summary Format

Each paper should be summarized in a way that can be reviewed in a short amount of time.

Required fields:

- title
- source
- published date
- authors
- link
- why this matters
- background/context
- what the paper did
- key findings
- product or business implication
- limitations or caution points

### News Summary Format

Each news item should be summarized in 3 to 4 sentences.

Required fields:

- title
- source
- published date
- link
- concise summary
- why this matters

## 11. Storage Scope

Metadata only. MVP should store:

- source type
- source name
- title
- abstract or snippet when available
- authors when available
- publication date
- URL
- keyword/query used
- deduplication fingerprint/similarity features
- generated summary
- run identifier

MVP should not store full source documents unless needed temporarily during processing.

## 12. Deduplication Requirements

- exact duplicate detection using normalized title and URL
- near-duplicate detection using text similarity on title and abstract/snippet
- keep the best canonical record when duplicates are found
- log merged records for traceability

## 13. Triggering And Operation

- manual trigger only for MVP
- support local CLI execution first
- optional lightweight API trigger can follow if useful
- every run should produce a timestamped output bundle

## 14. Delivery Format For MVP

Each run should output:

- machine-readable result set such as JSON
- human-readable Markdown report
- PDF summary optimized for NotebookLM review/upload

## 15. Success Criteria

- a PM can run a search without engineering support
- a PM can review the output bundle in under 10 minutes
- duplicate items are noticeably reduced
- summaries are useful enough to decide whether deeper reading is needed

## 16. Key Risks

- source inconsistency across RSS and crawled pages
- quality variance in relevance filtering
- similarity thresholds causing missed merges or false merges
- summary quality for scientific papers with sparse abstracts
- NotebookLM workflow friction if PDF packaging is poor

## 17. Recommended MVP Boundary

Phase 1 should prioritize:

- manual trigger
- PubMed + arXiv retrieval
- selected RSS feeds
- fallback crawler for a small number of important sources
- metadata storage
- similarity-based deduplication
- structured paper summaries
- concise news summaries
- PDF summary generation for NotebookLM
