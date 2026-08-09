# Beacon Support Assistant

A supervisor/worker multi-agent support assistant over a seeded ticket database and knowledge
base, with rule-based model routing between a cheap fast model and an expensive capable one,
per-trace telemetry, and a live dashboard.

## Running it

```bash
cp .env.example .env   # put your GEMINI_API_KEY in it
docker compose up --build
```

- Dashboard: http://localhost:5173
- API: http://localhost:8000 (docs at /docs)

First start downloads the embedding model (~90MB) and seeds 32 tickets + 12 KB articles.
Subsequent starts skip seeding.

Model tiers are configured entirely through env vars. Free-tier API keys have zero quota on
pro-family models, so `.env.example` includes a lite/flash split (cheap tier = flash-lite,
capable tier = flash) that runs the same two-tier routing on a free key. The architecture
doesn't care which two models fill the tiers.

## Architecture

```mermaid
flowchart TD
    Q[POST /query] --> S[Supervisor\nclassify intent + pick tier]
    S -->|kb intent| R[Retrieval worker\nsearch_knowledge_base\nget_document_chunk]
    S -->|ticket/aggregate intent| T[SQL worker\nsql_lookup_ticket\nsql_aggregate_query]
    S -->|summarize intent| M[Summarization worker\nsummarize_thread]
    R --> C[Compose\nvalidate against schema]
    T --> C
    M --> C
    C -->|invalid, retry once| C
    C -->|second failure| E[escalate_to_human]
    C -->|valid| A[Answer + trace_id]
    E --> A
    S -.->|spans| TEL[(telemetry table)]
    R -.-> TEL
    T -.-> TEL
    C -.-> TEL
```

The supervisor is a LangGraph `StateGraph`. It classifies the query (rule-based), picks the
model tier, and builds a worker plan. Workers run function-calling loops against their own
tool subset and drop evidence into shared state. Compose produces the final answer, validated
against a Pydantic schema — one retry on validation failure, then escalation to a human.

### Model routing

Routing is **rule-based, not a second model call** — deliberate: an extra classification call
adds latency and cost to every query for a decision that is usually obvious from the query
shape. A query routes to the pro tier when it contains more than one distinct question,
references two or more ticket ids, or needs ticket data and retrieval/aggregation together.
Everything else runs on flash. The decision and its reasons land in the telemetry row and are
shown on the dashboard.

### SQL safety

The SQL worker never executes model-generated SQL. `sql_aggregate_query` selects from five
parameterized templates (`count_by_status`, `count_by_category`, `avg_resolution_hours`,
`resolved_in_category`, `oldest_open`). Slower to extend than free-form SQL, but it removes
the entire injection/data-exposure class rather than trying to filter it.

## Evaluation

```bash
docker compose exec backend python -m eval.run_eval
```

Runs a 60-question set (36 KB, 12 ticket, 6 aggregate, 6 multi-step) against the full
supervisor/worker system and against a single-agent baseline (one flash agent, all tools, no
routing or validation), and prints both accuracy numbers. Grading is keyword-based against
facts from the seed data. Results are written to `backend/eval/results/`.

On free-tier API keys, keep the default `--sleep 7` (about 8 req/min); a full two-config run
takes ~30 minutes. Use `--limit 15` for a quick pass.

## Tests

```bash
docker compose exec backend pytest
```

Tests cover tool input/output schemas and the routing heuristics — no API key or database
needed.

## Limitations (known, not hidden)

- **Routing is heuristic.** An LLM-based complexity classifier is the obvious next step; the
  rule set here mis-tiers unusually phrased queries (they still get answered, just on the
  wrong cost tier).
- **"Similar tickets" means same category + resolved status**, via a fixed SQL template.
  Real similarity needs embeddings on tickets; the KB side has them, tickets don't yet.
- **Eval grading is keyword matching.** It measures factual recall against the seed data, not
  answer quality. An LLM-judge pass would be the upgrade.
- Conversation memory is a Redis list of recent turns prepended to the query — no
  summarization of long histories.
- Cost figures use per-token list prices configured in `backend/app/config.py`; adjust to
  your actual pricing.
- Single-process backend; the telemetry span exporter writes synchronously. Fine at demo
  scale, would batch under real load.
