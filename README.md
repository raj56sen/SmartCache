# SmartCache⚡

A beginner-friendly semantic caching layer for LLM applications. It embeds incoming questions, searches for semantically similar previous questions with FAISS, and reuses a cached answer when similarity passes a configurable threshold. Otherwise, it calls Gemini and stores the new response.

## Features

- Local text embeddings using Sentence Transformers.
- FAISS cosine-similarity search (normalized vectors + inner product).
- Configurable similarity threshold and cache TTL.
- Gemini generation on cache misses.
- Persistent FAISS index and JSON answer store.
- CSV request metrics and Streamlit dashboard.
- Estimated token-based generation cost and cache savings.
- Basic vector-store test.

## Architecture

```text
User question
     |
Local Sentence Transformer embedding
     |
FAISS nearest-neighbour search
     |
Similarity >= threshold?
   /          \
 YES           NO
  |             |
Cached answer  Gemini API
  |             |
  |          Save answer + vector
   \           /
     Metrics + dashboard
```

## Requirements

- Python 3.10–3.12 recommended.
- A Gemini API key from https://aistudio.google.com/apikey.
- Internet access on first run to download the embedding model and call Gemini.

## Windows / VS Code setup

Open this folder in VS Code. In the terminal:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then add your API key:

```env
GEMINI_API_KEY=your_actual_key
```

Never commit `.env` to GitHub.

## Run

```powershell
streamlit run app.py
```

The first launch downloads the Sentence Transformers model. The first question normally produces a cache MISS and calls Gemini. Ask the same question with different wording to test whether it produces a HIT. Similarity threshold is adjustable in the sidebar.

## Run tests

```powershell
pytest -q
```

## Metrics and interpretation

- Hit rate = cache hits / total requests × 100.
- Hit latency measures embedding + vector lookup + response retrieval.
- Miss latency measures embedding + lookup + Gemini generation + storage.
- P95 latency should be calculated from a sufficiently large benchmark set.
- Avoided generation cost is an estimate based on observed miss token usage and configured model prices.

### Pricing configuration

Set `INPUT_PRICE_PER_MILLION` and `OUTPUT_PRICE_PER_MILLION` in `.env` using the current price for the Gemini model you use. The app deliberately does not assume a fixed price because provider pricing and free-tier eligibility can change. With both values at zero, cost savings display as zero even though the app still measures cache hits and latency.

The current starter records actual token counts when returned by the Gemini SDK. For a more rigorous financial benchmark, run a repeated workload with representative prompts, account for cached input/output token distributions, embedding costs, and infrastructure costs.

## Important limitations

- Semantic similarity is not proof that two questions need the same answer. A high threshold reduces, but does not eliminate, false cache matches.
- This starter uses a single shared cache. For production, isolate cache entries by user, tenant, permissions, locale, model, prompt version, and other context that can change the correct answer.
- TTL is checked during retrieval; expired records remain in the FAISS index until the cache is cleared. A production implementation should periodically compact expired vectors.
- The starter's cost figures are estimates, not billing statements.
- The benchmark dataset is a seed dataset. Do not claim performance results until you run a repeatable workload and record the output.

## Suggested next improvements

1. Add a benchmark runner with baseline and cached modes.
2. Add P50/P95 latency, confidence and false-hit evaluation.
3. Add cache namespaces and prompt/model versioning.
4. Add Redis as a shared cache for multiple app workers.
5. Add authentication and request-level rate limiting.
6. Add automated TTL cleanup and cache compaction.

## Resume bullet (use only after validating your own results)

Built a Python-based semantic caching layer for LLM applications using Sentence Transformers and FAISS, with Gemini fallback on cache misses; instrumented cache hit rate, response latency, token usage, and estimated generation-cost savings.
