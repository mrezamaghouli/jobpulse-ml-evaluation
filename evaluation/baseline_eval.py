import argparse
import csv
import hashlib
import json
import math
import os
from collections import defaultdict
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

# The moment the synthetic snapshot describes: last_seen_at of every job.
DEFAULT_REFERENCE_TIME = "2026-12-20T09:00:00+00:00"

# Ranking settings read by the application, with the application's defaults.
RANKING_SETTINGS = {
    "JOB_SEARCH_EMBEDDING_MODEL": "sentence-transformers/all-MiniLM-L6-v2",
    "JOB_SEARCH_TITLE_WEIGHT": "0.36",
    "JOB_SEARCH_KEYWORD_WEIGHT": "0.30",
    "JOB_SEARCH_SEMANTIC_WEIGHT": "0.22",
    "JOB_SEARCH_FRESHNESS_WEIGHT": "0.08",
    "JOB_SEARCH_QUALITY_WEIGHT": "0.04",
    "JOB_SEARCH_TITLE_FLOOR": "0.95",
    "JOB_SEARCH_SEMANTIC_THRESHOLD": "0.28",
    "JOB_SEARCH_MIN_RELEVANCE_SCORE": "0.38",
    "JOB_SEARCH_KEYWORD_MIN_RELEVANCE_SCORE": "0.12",
    "JOB_SEARCH_FILTER_LOW_QUALITY": "true",
    "JOB_SEARCH_MIN_QUALITY_SCORE": "0.18",
    "JOB_SEARCH_CANDIDATE_LIMIT": "3000",
    "JOB_SEARCH_CANDIDATE_MAX_LIMIT": "10000",
}


def parse_reference_time(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise argparse.ArgumentTypeError(f"Invalid ISO 8601 time: {value}")

    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("Reference time needs a UTC offset")

    return parsed.astimezone(timezone.utc)


def fixed_datetime_class(reference_time):
    """A datetime whose now() is always reference_time."""

    class FixedDatetimeMeta(type):
        # Ordinary datetime values from the database must still match.
        def __instancecheck__(cls, instance):
            return isinstance(instance, datetime)

    class FixedDatetime(datetime, metaclass=FixedDatetimeMeta):
        @classmethod
        def now(cls, tz=None):
            if tz is None:
                return reference_time.replace(tzinfo=None)
            return reference_time.astimezone(tz)

    return FixedDatetime


def resolve_ranking_settings():
    """Make every setting explicit, so the recorded values are the used ones."""
    for name, default in RANKING_SETTINGS.items():
        os.environ.setdefault(name, default)

    return {name: os.environ[name] for name in RANKING_SETTINGS}


def package_version(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def calculate_metrics(retrieved_ids, judgments, k):
    retrieved_ids = retrieved_ids[:k]

    if len(retrieved_ids) != len(set(retrieved_ids)):
        raise ValueError("Duplicate retrieved job IDs")

    grades = [judgments[job_id] for job_id in retrieved_ids]
    relevant_total = sum(g > 0 for g in judgments.values())
    hits = sum(g > 0 for g in grades)

    def dcg(values):
        return sum(
            (2 ** grade - 1) / math.log2(rank + 2)
            for rank, grade in enumerate(values)
        )

    ideal = sorted(judgments.values(), reverse=True)[:k]
    ideal_dcg = dcg(ideal)

    reciprocal_rank = next(
        (1 / rank for rank, grade in enumerate(grades, 1)
         if grade > 0),
        0.0,
    )

    return {
        "retrieved_count": len(retrieved_ids),
        "relevant_count": relevant_total,
        "relevant_retrieved": hits,
        f"ndcg_at_{k}": dcg(grades) / ideal_dcg if ideal_dcg else 0.0,
        f"recall_at_{k}": hits / relevant_total if relevant_total else 0.0,
        f"precision_at_{k}": hits / k,
        f"mrr_at_{k}": reciprocal_rank,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).parent / "data")
    parser.add_argument("--query-id")
    parser.add_argument("--slice")
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--output-dir", type=Path,
                        default=Path("evaluation/results"))
    parser.add_argument("--config-name", default="baseline")
    parser.add_argument("--reference-time", type=parse_reference_time,
                        default=DEFAULT_REFERENCE_TIME,
                        help="Fixed ISO 8601 time used for freshness scoring")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()

    if not 1 <= args.k <= 500:
        parser.error("--k must be between 1 and 500")

    queries = read_csv(args.data_dir / "queries.csv")
    catalog = read_csv(args.data_dir / "jobs_catalog.csv")
    qrels = read_csv(args.data_dir / "qrels.csv")

    catalog_ids = {int(row["id"]) for row in catalog}
    query_ids = {row["query_id"] for row in queries}

    if len(query_ids) != len(queries):
        raise ValueError("Duplicate query IDs")

    if len(catalog_ids) != len(catalog):
        raise ValueError("Duplicate catalog IDs")

    judgments = defaultdict(dict)

    for row in qrels:
        query_id = row["query_id"]
        job_id = int(row["job_id"])
        relevance = int(row["relevance"])

        if query_id not in query_ids:
            raise ValueError("Unknown query ID")

        if job_id not in catalog_ids:
            raise ValueError("Unknown job ID")

        if relevance not in (0, 1, 2):
            raise ValueError("Invalid relevance grade")

        if job_id in judgments[query_id]:
            raise ValueError("Duplicate judgment")

        judgments[query_id][job_id] = relevance

    for query_id in query_ids:
        if set(judgments[query_id]) != catalog_ids:
            raise ValueError(f"Incomplete judgments: {query_id}")

        if 2 not in judgments[query_id].values():
            raise ValueError(f"No highly relevant jobs: {query_id}")

    selected = [
        row for row in queries
        if (not args.query_id or row["query_id"] == args.query_id)
        and (not args.slice or row["slice"] == args.slice)
    ]

    if not selected:
        parser.error("No matching queries")

    print(f"Catalog jobs: {len(catalog_ids)}")
    print(f"Total queries: {len(queries)}")
    print(f"Total judgments: {len(qrels)}")
    print(f"Selected queries: {len(selected)}")

    if args.validate_only:
        print("Dataset validation passed. No retrieval executed.")
        return

    from app import search_quality
    from app.repositories import jobs_postgres_repository as repository

    # Freshness must not depend on the day the evaluation runs.
    fixed_datetime = fixed_datetime_class(args.reference_time)
    repository.datetime = fixed_datetime
    search_quality.datetime = fixed_datetime

    ranking_settings = resolve_ranking_settings()

    # Evaluation must not generate search analytics events.
    repository.record_job_search_event = lambda *a, **kw: None

    results = []

    for row in selected:
        query_id = row["query_id"]

        response = repository.get_all_jobs_from_db(
            query=row["query"],
            active_only=True,
            page=1,
            limit=args.k,
            sort_by="relevance",
            sort_order="desc",
        )

        if response.get("search_mode") != "hybrid":
            raise RuntimeError(f"Unexpected search mode: {query_id}")

        retrieved_ids = [
            int(job["id"]) for job in response["results"]
        ]

        if not set(retrieved_ids).issubset(catalog_ids):
            raise ValueError("Retrieved IDs outside evaluation catalog")

        metrics = calculate_metrics(
            retrieved_ids,
            judgments[query_id],
            args.k,
        )

        result = {
            "query_id": query_id,
            "slice": row["slice"],
            "query": row["query"],
            "ranking_config": args.config_name,
            "k": args.k,
            **metrics,
            "retrieved_job_ids": retrieved_ids,
        }

        results.append(result)

        print(
            f"{query_id}: "
            f"nDCG={metrics[f'ndcg_at_{args.k}']:.4f}, "
            f"Recall={metrics[f'recall_at_{args.k}']:.4f}"
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    with (args.output_dir / "per_query.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(results, file, indent=2)

    with (args.output_dir / "per_query.csv").open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=list(results[0]))
        writer.writeheader()

        for result in results:
            writer.writerow({
                **result,
                "retrieved_job_ids": json.dumps(
                    result["retrieved_job_ids"]
                ),
            })

    run_metadata = {
        "ranking_config": args.config_name,
        "k": args.k,
        "reference_time": args.reference_time.isoformat(),
        "ranking_settings": ranking_settings,
        "evaluated_queries": [row["query_id"] for row in selected],
        "commit": os.getenv("GITHUB_SHA"),
        "data_sha256": {
            name: hashlib.sha256(
                (args.data_dir / name).read_bytes()
            ).hexdigest()
            for name in ("queries.csv", "jobs_catalog.csv", "qrels.csv")
        },
        "package_versions": {
            name: package_version(name)
            for name in ("torch", "sentence-transformers", "transformers",
                         "numpy")
        },
    }

    with (args.output_dir / "run_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(run_metadata, file, indent=2)

    print(f"Results saved to {args.output_dir}")


if __name__ == "__main__":
    main()
