# shop-search

[![CI](https://github.com/iwang-1/shop-search/actions/workflows/ci.yml/badge.svg)](https://github.com/iwang-1/shop-search/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Product search from scratch: a Python/FastAPI service with its own BM25 index, typo tolerance, filters, facets and autocomplete, an offline relevance-evaluation harness, and a React + TypeScript search UI.

## What's inside

- **Index (`shop_search/index.py`)** - tokenizer with a small suffix stemmer; BM25 (k1=1.2, b=0.75) over title plus a lightly boosted brand; one-edit typo correction via a symmetric-delete index (substitution, deletion, insertion, adjacent transposition) choosing the most common known term; optional merchant-rating prior; price/brand filters; brand facet counts; prefix suggestions.
- **Evaluation (`evaluate.py`, `data.py`)** - 2,000-product synthetic catalogue and 150 judged queries (half with a typo in the product word). Graded relevance (3/2/1/0) is computed from the generating attributes, independent of the ranker; metrics are NDCG@10 and MRR.
- **API (`api.py`)** - `GET /search`, `GET /suggest` with input validation (limits, length).
- **UI (`web/`)** - debounced search box, `AbortController` so stale responses never overwrite newer ones, brand facet chips, empty state; Playwright tests run against the real API.

On the 83 typo queries, NDCG@10 is 0.17 (typo correction off) vs 1.00 (on); on the 67 clean queries it is 1.00 either way.

## Run the tests

```sh
python -m venv .venv && .venv/bin/pip install fastapi uvicorn httpx pytest && .venv/bin/python -m pytest
cd web && npm i && npx playwright test
```

## Scope and limits
The catalogue and judgments are synthetic and structured, so the 1.00 scores show the harness and the typo path work, not that this would rank a real catalogue well (the queries are too easy to separate ranking variants beyond typos). In-memory index, no embeddings or learning-to-rank, no query logs, click data, merchants or users, no deployment.
