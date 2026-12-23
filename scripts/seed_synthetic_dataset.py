"""Seed the isolated JobPulse database with a deterministic synthetic dataset.

Every company, job and URL is invented. URLs use the reserved ".example"
domain, so they never resolve to a real site.

Usage, from the application root:
    python -m scripts.seed_synthetic_dataset --dry-run   # no database access
    python -m scripts.seed_synthetic_dataset

Safety:
- everything runs in one transaction: it is committed completely or not at all;
- rerunning inserts only missing rows and never updates or deletes anything;
- it refuses to run if the database holds any row this script did not create.
"""

import argparse
import hashlib
import json
import random
from collections import Counter
from datetime import datetime, timedelta

SEED = 20261220
COMPANY_COUNT = 1031
JOB_COUNT = 1294
SOURCE = "synthetic"
BASE_URL = "https://synthetic-jobs.example"
# Fixed on purpose, so two runs on different days produce identical rows.
ANCHOR = datetime(2026, 12, 20, 9, 0, 0)
LOCK_KEY = 2026122001

NAME_START = [
    "Alder", "Bramble", "Cinder", "Dapple", "Ember", "Fennel", "Glimmer", "Hollow",
    "Indigo", "Juniper", "Kestrel", "Lantern", "Marrow", "Nettle", "Ochre", "Pebble",
    "Quill", "Rowan", "Saffron", "Thistle", "Umber", "Velvet", "Willow", "Yarrow",
]
NAME_END = [
    "brook", "crest", "dale", "fall", "field", "forge", "gate", "grove",
    "haven", "loft", "mere", "moor", "reach", "ridge", "spire", "wick",
]
INDUSTRIES = [
    ("Analytics", "Data and Analytics"), ("Health", "Healthcare Technology"),
    ("Finance", "Financial Services"), ("Logistics", "Supply Chain"),
    ("Learning", "Education Technology"), ("Energy", "Energy"),
    ("Retail", "E-commerce"), ("Robotics", "Industrial Automation"),
    ("Security", "Cybersecurity"), ("Media", "Digital Media"),
]
COMPANY_SIZES = ["11-50", "51-200", "201-500", "501-1000", "1001-5000"]
LOCATIONS = [
    "Toronto, Ontario, Canada", "Vancouver, British Columbia, Canada",
    "Montreal, Quebec, Canada", "Calgary, Alberta, Canada",
    "Ottawa, Ontario, Canada", "Edmonton, Alberta, Canada",
    "Halifax, Nova Scotia, Canada", "Winnipeg, Manitoba, Canada",
]
SENIORITIES = [("Entry level", "Junior ", 0.8), ("Associate", "", 0.9),
               ("Mid-Senior level", "Senior ", 1.2), ("Director", "Lead ", 1.45)]
SENIORITY_WEIGHTS = [20, 35, 35, 10]
JOB_TYPES = ["Full-time", "Contract", "Part-time", "Internship"]
JOB_TYPE_WEIGHTS = [80, 13, 4, 3]

# weight, base salary, titles, skills, responsibilities. The last three domains
# are deliberate contrast: a technical query should not rank them highly.
DOMAINS = {
    "machine_learning": (14, 125000, ["Machine Learning Engineer", "Applied Machine Learning Engineer", "ML Research Engineer"],
        ["PyTorch", "TensorFlow", "scikit-learn", "Python", "feature engineering", "model evaluation", "distributed training", "ranking models"],
        ["train and evaluate supervised models on large tabular and text datasets", "design offline experiments and compare models against strong baselines",
         "reduce inference latency for models that serve live traffic", "investigate training instability and data leakage"]),
    "data_science": (12, 110000, ["Data Scientist", "Product Data Scientist", "Decision Scientist"],
        ["Python", "SQL", "statistics", "A/B testing", "causal inference", "pandas", "forecasting", "data visualization"],
        ["turn ambiguous product questions into testable hypotheses", "design controlled experiments and explain the results to stakeholders",
         "build demand forecasts and quantify their uncertainty", "create dashboards that track customer behaviour"]),
    "ai_engineering": (11, 130000, ["AI Engineer", "NLP Engineer", "Generative AI Engineer"],
        ["natural language processing", "large language models", "retrieval-augmented generation", "vector search", "Transformers", "Python", "prompt evaluation", "text embeddings"],
        ["build question answering systems over internal documents", "fine-tune language models for text classification and summarization",
         "design evaluation sets that expose hallucinated answers", "improve semantic retrieval quality with better embeddings"]),
    "backend": (14, 112000, ["Backend Developer", "Python Backend Developer", "Backend Engineer"],
        ["Python", "FastAPI", "PostgreSQL", "REST APIs", "Redis", "message queues", "Django", "API security"],
        ["design and maintain REST services used by web and mobile clients", "optimize slow PostgreSQL queries and database schemas",
         "add caching and background jobs to high-traffic endpoints", "write integration tests for payment and account services"]),
    "mlops": (10, 128000, ["MLOps Engineer", "Machine Learning Platform Engineer", "ML Infrastructure Engineer"],
        ["Docker", "Kubernetes", "MLflow", "model serving", "Airflow", "CI/CD", "model monitoring", "Terraform"],
        ["package and deploy machine learning models in containers", "monitor model drift and resource usage in production",
         "automate retraining pipelines and model release approvals", "manage GPU scheduling for training workloads"]),
    "devops": (10, 118000, ["DevOps Engineer", "Site Reliability Engineer", "Cloud Infrastructure Engineer"],
        ["Kubernetes", "Terraform", "AWS", "Linux", "Prometheus", "Grafana", "GitHub Actions", "incident response"],
        ["operate cloud infrastructure with clear reliability targets", "automate deployments and rollbacks",
         "lead incident reviews and remove recurring causes of downtime", "build alerting that surfaces real customer impact"]),
    "frontend": (10, 102000, ["Frontend Developer", "React Developer", "UI Engineer"],
        ["React", "TypeScript", "CSS", "accessibility", "Next.js", "design systems", "web performance", "Playwright"],
        ["build responsive interfaces from detailed designs", "improve page load time and keyboard accessibility",
         "maintain a shared component library", "work with designers on user flows and prototypes"]),
    "data_engineering": (10, 119000, ["Data Engineer", "Analytics Engineer", "Data Platform Engineer"],
        ["Spark", "Airflow", "dbt", "SQL", "Kafka", "data modelling", "Snowflake", "data quality"],
        ["build batch and streaming pipelines for reporting", "model warehouse tables that analysts can trust",
         "detect late or malformed data before it reaches users", "reduce the cost of large transformation jobs"]),
    "software": (9, 108000, ["Software Engineer", "Full Stack Developer", "Java Software Engineer"],
        ["Java", "Go", "system design", "automated testing", "Git", "microservices", "Node.js", "code review"],
        ["deliver features from design through release", "break a legacy application into maintainable services",
         "diagnose concurrency bugs in production systems", "mentor colleagues through careful code review"]),
    "healthcare": (4, 88000, ["Registered Nurse", "Clinical Care Coordinator"],
        ["patient assessment", "medication administration", "care planning", "infection control", "clinical documentation"],
        ["assess patients and update their care plans", "coordinate treatment with physicians and families"]),
    "accounting": (4, 76000, ["Staff Accountant", "Financial Controller"],
        ["bookkeeping", "month-end close", "tax preparation", "financial reporting", "reconciliation"],
        ["prepare monthly financial statements", "reconcile accounts and support the annual audit"]),
    "marketing": (4, 74000, ["Marketing Coordinator", "Content Marketing Manager"],
        ["campaign planning", "copywriting", "brand strategy", "social media", "event planning"],
        ["plan campaigns and measure their reach", "write articles and newsletters for customers"]),
}

REQUIRED_COLUMNS = {
    "companies": {"id", "linkedin_company_url", "name", "website_url", "industry",
                  "company_size", "headquarters", "about", "created_at", "updated_at"},
    "jobs": {"id", "linkedin_job_id", "title", "company", "company_id", "company_linkedin_url",
             "location", "remote", "work_mode", "job_type", "seniority", "salary_min", "salary_max",
             "currency", "source", "job_url", "job_description", "date_posted", "date_posted_at",
             "apply_type", "apply_url", "apply_label", "first_seen_at", "last_seen_at", "is_active"},
}


def build_companies(rng):
    stems = [start + end for start in NAME_START for end in NAME_END]
    pairs = [(stem, industry) for stem in stems for industry in INDUSTRIES]
    companies = []
    for number, (stem, (suffix, industry)) in enumerate(rng.sample(pairs, COMPANY_COUNT), 1):
        name = f"{stem} {suffix}"
        url = f"{BASE_URL}/companies/{number:05d}"
        companies.append({
            "linkedin_company_url": url,
            "name": name,
            "website_url": f"{url}/site",
            "industry": industry,
            "company_size": rng.choice(COMPANY_SIZES),
            "headquarters": rng.choice(LOCATIONS),
            "about": f"{name} is a fictional {industry.lower()} company created for testing.",
            "created_at": ANCHOR,
            "updated_at": ANCHOR,
        })
    return companies


def build_jobs(rng, companies):
    # Every company gets one job; the remainder goes to randomly chosen ones.
    owners = companies + rng.choices(companies, k=JOB_COUNT - COMPANY_COUNT)
    rng.shuffle(owners)
    domain_names = list(DOMAINS)
    domain_weights = [DOMAINS[name][0] for name in domain_names]
    jobs = []
    for number, company in enumerate(owners, 1):
        domain = rng.choices(domain_names, domain_weights)[0]
        _, base_salary, titles, skills, duties = DOMAINS[domain]
        job_type = rng.choices(JOB_TYPES, JOB_TYPE_WEIGHTS)[0]
        # Internships are always entry level.
        levels = SENIORITIES[:1] if job_type == "Internship" else SENIORITIES
        seniority, prefix, factor = rng.choices(levels, SENIORITY_WEIGHTS[:len(levels)])[0]
        title = prefix + rng.choice(titles)
        work_mode = rng.choices(["remote", "hybrid", "onsite"], [35, 40, 25])[0]
        location = rng.choice(LOCATIONS)
        chosen = rng.sample(skills, min(5, len(skills)))
        tasks = rng.sample(duties, 2)
        has_salary = rng.random() < 0.7
        salary_min = int(round(base_salary * factor * rng.uniform(0.9, 1.1), -3))
        apply_type = rng.choices(["external", "easy_apply", "unknown"], [60, 30, 10])[0]
        job_url = f"{BASE_URL}/jobs/{number:05d}"
        posted = ANCHOR - timedelta(hours=rng.randint(1, 45 * 24))
        place = {"remote": "This role is fully remote within Canada.",
                 "hybrid": f"This is a hybrid role based in {location}.",
                 "onsite": f"This role is on site in {location}."}[work_mode]
        years = {"Entry level": "0 to 2", "Associate": "2 to 4",
                 "Mid-Senior level": "5 or more", "Director": "8 or more"}[seniority]
        jobs.append({
            "linkedin_job_id": f"synthetic-{number:05d}",
            "title": title,
            "company": company["name"],
            "company_linkedin_url": company["linkedin_company_url"],
            "location": location,
            "remote": work_mode == "remote",
            "work_mode": work_mode,
            "job_type": job_type,
            "seniority": seniority,
            "salary_min": salary_min if has_salary else None,
            "salary_max": int(round(salary_min * 1.25, -3)) if has_salary else None,
            "currency": "CAD" if has_salary else None,
            "source": SOURCE,
            "job_url": job_url,
            "job_description": (
                f"{company['name']} is hiring a {title}. {place}\n\n"
                f"What you will do: {tasks[0]}, and {tasks[1]}.\n\n"
                f"What you bring: {years} years of relevant experience, and practical knowledge of "
                f"{', '.join(chosen[:-1])} and {chosen[-1]}."
            ),
            "date_posted": posted.date().isoformat(),
            "date_posted_at": posted,
            "apply_type": apply_type,
            "apply_url": None if apply_type == "unknown" else f"{job_url}/apply",
            "apply_label": {"external": "Apply", "easy_apply": "Easy Apply", "unknown": None}[apply_type],
            "first_seen_at": posted,
            "last_seen_at": ANCHOR,
            "is_active": True,
        })
    return jobs


def build_dataset():
    rng = random.Random(SEED)
    companies = build_companies(rng)
    return companies, build_jobs(rng, companies)


def checksum(companies, jobs):
    payload = json.dumps([companies, jobs], sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def check_schema(cursor):
    for table, needed in REQUIRED_COLUMNS.items():
        cursor.execute(
            """
            SELECT column_name, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = %s;
            """,
            (table,),
        )
        rows = cursor.fetchall()
        missing = needed - {row[0] for row in rows}
        if missing:
            raise SystemExit(f"Incompatible schema: {table} lacks {sorted(missing)}. Nothing was changed.")
        uncovered = [name for name, nullable, default in rows
                     if nullable == "NO" and default is None and name not in needed]
        if uncovered:
            raise SystemExit(f"Incompatible schema: {table} requires {uncovered}. Nothing was changed.")


def check_only_synthetic_rows(cursor):
    cursor.execute("SELECT COUNT(*) FROM jobs WHERE source IS DISTINCT FROM %s;", (SOURCE,))
    foreign_jobs = cursor.fetchone()[0]
    cursor.execute(
        "SELECT COUNT(*) FROM companies WHERE linkedin_company_url IS NULL OR linkedin_company_url NOT LIKE %s;",
        (f"{BASE_URL}/companies/%",),
    )
    foreign_companies = cursor.fetchone()[0]
    if foreign_jobs or foreign_companies:
        raise SystemExit(
            f"Refusing to run: found {foreign_jobs} jobs and {foreign_companies} companies that this "
            "script did not create. This may not be the isolated database. Nothing was changed."
        )


def insert_missing(cursor, table, rows):
    """Insert rows, skip the ones already present, return the number inserted."""
    columns = list(rows[0])
    sql = (f"INSERT INTO {table} ({', '.join(columns)}) "
           f"VALUES ({', '.join(['%s'] * len(columns))}) ON CONFLICT DO NOTHING;")
    inserted = 0
    for row in rows:
        cursor.execute(sql, [row[column] for column in columns])
        inserted += cursor.rowcount
    return inserted


def seed(connection, companies, jobs):
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s);", (LOCK_KEY,))
        check_schema(cursor)
        check_only_synthetic_rows(cursor)

        new_companies = insert_missing(cursor, "companies", companies)
        cursor.execute("SELECT linkedin_company_url, id FROM companies;")
        company_ids = dict(cursor.fetchall())
        new_jobs = insert_missing(
            cursor, "jobs",
            [dict(job, company_id=company_ids[job["company_linkedin_url"]]) for job in jobs],
        )

        cursor.execute("SELECT (SELECT COUNT(*) FROM companies), (SELECT COUNT(*) FROM jobs);")
        totals = cursor.fetchone()
        if tuple(totals) != (len(companies), len(jobs)):
            raise SystemExit(f"Unexpected totals {tuple(totals)}. Rolled back, nothing was changed.")

    print(f"Companies: inserted {new_companies}, already present {len(companies) - new_companies}, total {totals[0]}")
    print(f"Jobs:      inserted {new_jobs}, already present {len(jobs) - new_jobs}, total {totals[1]}")


def main():
    parser = argparse.ArgumentParser(description="Seed the isolated database with synthetic data.")
    parser.add_argument("--dry-run", action="store_true", help="build and summarize the data without a database")
    args = parser.parse_args()

    companies, jobs = build_dataset()
    print(f"Generated {len(companies)} companies and {len(jobs)} jobs (seed {SEED})")
    print(f"Dataset checksum: {checksum(companies, jobs)}")

    if args.dry_run:
        print("Work modes:", dict(Counter(job["work_mode"] for job in jobs)))
        print("Sample job:", json.dumps(jobs[0], indent=2, default=str))
        print("Dry run: the database was not contacted.")
        return

    import psycopg2

    from app.config import get_postgres_config

    connection = psycopg2.connect(**get_postgres_config())
    try:
        with connection:  # commit on success, roll back on any exception
            seed(connection, companies, jobs)
    finally:
        connection.close()
    print("Seeding finished.")


if __name__ == "__main__":
    main()
