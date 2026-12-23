# JobPulse ML Evaluation

An isolated evaluation environment for the JobPulse hybrid
job retrieval system, using synthetic job listings and
query-level relevance judgments.

## Architecture

- Python 3.12
- FastAPI
- PostgreSQL 16
- PyTorch
- Sentence Transformers
- Docker Compose
- all-MiniLM-L6-v2 embedding model

## Evaluation Dataset

- 1,294 synthetic job listings
- 1,031 synthetic companies
- 1,294 stored embeddings
- 384-dimensional embedding vectors
- 48 evaluation queries
- 62,112 graded relevance judgments

The evaluation queries are divided into four categories:

- Exact title matching
- Semantic paraphrases
- Multiple skill requirements
- Seniority and work-mode constraints

Each category contains 12 queries.

## Evaluation Metrics

- nDCG@10
- Recall@10
- Precision@10
- MRR@10

## Ranking Configuration

The default hybrid ranking configuration uses:

| Component | Weight |
|-----------|--------|
| Title matching | 0.36 |
| Keyword matching | 0.30 |
| Semantic similarity | 0.22 |
| Freshness | 0.08 |
| Posting quality | 0.04 |

The default title score floor multiplier is 0.95.

Ranking weights can be configured through environment variables.

## Local Setup

Requirements:

- Docker Desktop
- Docker Compose with support for !override
- Internet access for initial dependency and model downloads

Create the local environment file, then replace the placeholder
values in it:

    cp .env.example .env

Start PostgreSQL. On first start with a new volume, the schema is
created automatically from `db/schema.sql`:

    docker compose up -d db

Wait until PostgreSQL is healthy.

Load the synthetic dataset. The fixture contains data only, so run
this once, against a new database whose tables are still empty:

    gzip -dc evaluation/fixtures/synthetic_dataset.sql.gz | \
    docker compose exec -T db sh -c \
    'psql -X -v ON_ERROR_STOP=1 --single-transaction \
    -U "$POSTGRES_USER" -d "$POSTGRES_DB"'

Build and start the API:

    docker compose up -d --build api

Copy the evaluation files into the API container:

    docker compose cp evaluation api:/app/

Validate the evaluation dataset without running retrieval:

    docker compose exec -T api \
    python -m evaluation.baseline_eval --validate-only

## Data Provenance

The original JobPulse application and crawler were developed
by the project author.

This evaluation environment contains synthetic job listings
and synthetic company records. The original collected LinkedIn
dataset is not included.

The synthetic data generation script
(`scripts/seed_synthetic_dataset.py`) was written by
Anthropic Claude at the project author's request.

Evaluation queries, relevance judgment rules, and the
baseline evaluation harness were prepared with assistance
from OpenAI ChatGPT. The fixed reference time and run metadata
in the harness were added by Anthropic Claude.

This README was drafted with OpenAI ChatGPT and revised with
Anthropic Claude.

Relevance judgments are deterministic, rule-based,
silver-standard labels rather than human-annotated
gold-standard judgments.

Stored embeddings were generated from synthetic records
using the all-MiniLM-L6-v2 model.

## Limitations

- Synthetic data may not represent real-world job distributions.
- Each evaluation category contains only 12 queries.
- Relevance judgments may contain labeling errors.
- Freshness is scored at a fixed reference time, 2026-12-20 09:00
  UTC by default, so results do not reflect live freshness.
- Third-party dependencies and models retain their own licenses.
- The original application's crawler, deployment and admin code and
  its frontend are not included.

## License

Original project code is released under the MIT License.
Third-party components remain subject to their own licenses.
