# Intelligence Collector

Manual-triggered research and news intelligence collector for product managers.

## MVP Scope

- keyword and Boolean query input
- paper collection from PubMed and arXiv
- news collection from RSS plus crawler fallback
- metadata-only storage
- similarity-based deduplication
- PM-oriented summaries
- Markdown and PDF digest generation for NotebookLM upload

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
intelligence-collector --query "AI radiology AND breast cancer"
```

## CLI Options

```bash
intelligence-collector \
  --query "SaMD AND regulation" \
  --days 7 \
  --max-papers 8 \
  --max-news 8
```

Optional environment variables:

- `NCBI_EMAIL`: recommended by NCBI for E-utilities requests
- `NCBI_API_KEY`: optional higher-rate access for PubMed API

Outputs are written to `outputs/<timestamp>/`.

## Current Status

The project now fetches live data from PubMed, arXiv, and selected RSS feeds. Summarization is still template-based; the next upgrade is replacing that with an LLM-backed structured summarizer.

## Web App

```bash
source .venv/bin/activate
intelligence-collector-web
```

Open `http://127.0.0.1:8000`.

## Vercel Deployment

The repository is now prepared for Vercel with:

- `api/index.py` as the FastAPI entrypoint
- `public/` for static assets
- `vercel.json` rewrites for `/api/*` and `/detail/:id`

Deploy steps:

```bash
npm i -g vercel
vercel
vercel --prod
```

Recommended environment variables in Vercel:

- `NCBI_EMAIL`
- `NCBI_API_KEY`

You can test the deployment shape locally with:

```bash
vercel dev
```
