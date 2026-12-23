# Independent synthetic relevance judgments

Generated with ChatGPT before recording from the user-provided synthetic catalog. These are deterministic silver-standard labels, not independently human-annotated gold labels. No retrieval results, model scores or embeddings were used. Every pair is explicitly judged under the following operational rubric. Grade 0 = irrelevant under rubric, 1 = partial, 2 = high. For Recall@10 use grades >=1 as relevant (also report grade-2-only sensitivity if desired). For graded nDCG use gain 2^grade-1. Metadata seniority and work mode are authoritative for explicit constraints; title prefixes are stripped for occupational matching. Skill evidence is limited to the explicit practical-knowledge section. Paraphrases were authored by semantic interpretation of catalog duties; automated matching checks those duty phrases, not the query text. Family mappings are expert-designed proxies and can miss cross-family relevance. Template repetition, narrow occupational coverage and correlated queries limit external validity and bootstrap inference. No exhaustive human semantic review was performed; manually audit samples of all grades before relying on labels. Reproduce with Python 3: `python3 generate_qrels.py /path/to/jobs_catalog.csv`. The source hash is in the validation report. No ranking experiments were run.

## Query-specific rubric

| ID | Query | Rule | Grade 2 count |
|---|---|---|---:|
| Q001 | Machine Learning Engineer | 2: base title Machine Learning Engineer; 1: other family roles; 0: outside family. | 62 |
| Q002 | NLP Engineer | 2: base title NLP Engineer; 1: other family roles; 0: outside family. | 40 |
| Q003 | MLOps Engineer | 2: base title MLOps Engineer; 1: other family roles; 0: outside family. | 49 |
| Q004 | Python Backend Developer | 2: base title Python Backend Developer; 1: other family roles; 0: outside family. | 56 |
| Q005 | Data Engineer | 2: base title Data Engineer; 1: other family roles; 0: outside family. | 35 |
| Q006 | Product Data Scientist | 2: base title Product Data Scientist; 1: other family roles; 0: outside family. | 46 |
| Q007 | React Developer | 2: base title React Developer; 1: other family roles; 0: outside family. | 28 |
| Q008 | Site Reliability Engineer | 2: base title Site Reliability Engineer; 1: other family roles; 0: outside family. | 49 |
| Q009 | Java Software Engineer | 2: base title Java Software Engineer; 1: other family roles; 0: outside family. | 37 |
| Q010 | Registered Nurse | 2: base title Registered Nurse; 1: other family roles; 0: outside family. | 24 |
| Q011 | Staff Accountant | 2: base title Staff Accountant; 1: other family roles; 0: outside family. | 21 |
| Q012 | Content Marketing Manager | 2: base title Content Marketing Manager; 1: other family roles; 0: outside family. | 28 |
| Q013 | Investigate unstable training runs and leakage in predictive systems | 2: family role and explicit duty "investigate training instability and data leakage"; 1: family role without that duty; 0: outside family. | 75 |
| Q014 | Answer questions using company documents | 2: family role and explicit duty "build question answering systems over internal documents"; 1: family role without that duty; 0: outside family. | 70 |
| Q015 | Automate approval and retraining of deployed models | 2: family role and explicit duty "automate retraining pipelines and model release approvals"; 1: family role without that duty; 0: outside family. | 62 |
| Q016 | Improve sluggish relational database requests | 2: family role and explicit duty "optimize slow PostgreSQL queries and database schemas"; 1: family role without that duty; 0: outside family. | 68 |
| Q017 | Catch malformed records before reporting | 2: family role and explicit duty "detect late or malformed data before it reaches users"; 1: family role without that duty; 0: outside family. | 60 |
| Q018 | Estimate future demand with uncertainty | 2: family role and explicit duty "build demand forecasts and quantify their uncertainty"; 1: family role without that duty; 0: outside family. | 64 |
| Q019 | Make websites usable with a keyboard and faster to load | 2: family role and explicit duty "improve page load time and keyboard accessibility"; 1: family role without that duty; 0: outside family. | 53 |
| Q020 | Investigate outages and prevent repeat failures | 2: family role and explicit duty "lead incident reviews and remove recurring causes of downtime"; 1: family role without that duty; 0: outside family. | 65 |
| Q021 | Find race conditions in live applications | 2: family role and explicit duty "diagnose concurrency bugs in production systems"; 1: family role without that duty; 0: outside family. | 52 |
| Q022 | Evaluate patient needs and revise treatment plans | 2: family role and explicit duty "assess patients and update their care plans"; 1: family role without that duty; 0: outside family. | 57 |
| Q023 | Balance financial accounts and assist auditors | 2: family role and explicit duty "reconcile accounts and support the annual audit"; 1: family role without that duty; 0: outside family. | 47 |
| Q024 | Produce customer articles and email publications | 2: family role and explicit duty "write articles and newsletters for customers"; 1: family role without that duty; 0: outside family. | 47 |
| Q025 | Jobs requiring PyTorch and model evaluation | 2: both listed skills ['PyTorch', 'model evaluation']; 1: exactly one; 0: neither. All occupations eligible. | 65 |
| Q026 | Jobs requiring Transformers and vector search | 2: both listed skills ['Transformers', 'vector search']; 1: exactly one; 0: neither. All occupations eligible. | 45 |
| Q027 | Jobs requiring Docker and MLflow | 2: both listed skills ['Docker', 'MLflow']; 1: exactly one; 0: neither. All occupations eligible. | 43 |
| Q028 | Jobs requiring Python and PostgreSQL | 2: both listed skills ['Python', 'PostgreSQL']; 1: exactly one; 0: neither. All occupations eligible. | 63 |
| Q029 | Jobs requiring Spark and Airflow | 2: both listed skills ['Spark', 'Airflow']; 1: exactly one; 0: neither. All occupations eligible. | 39 |
| Q030 | Jobs requiring Python and causal inference | 2: both listed skills ['Python', 'causal inference']; 1: exactly one; 0: neither. All occupations eligible. | 39 |
| Q031 | Jobs requiring React and TypeScript | 2: both listed skills ['React', 'TypeScript']; 1: exactly one; 0: neither. All occupations eligible. | 46 |
| Q032 | Jobs requiring Terraform and Kubernetes | 2: both listed skills ['Terraform', 'Kubernetes']; 1: exactly one; 0: neither. All occupations eligible. | 86 |
| Q033 | Jobs requiring Java and automated testing | 2: both listed skills ['Java', 'automated testing']; 1: exactly one; 0: neither. All occupations eligible. | 40 |
| Q034 | Jobs requiring patient assessment and infection control | 2: both listed skills ['patient assessment', 'infection control']; 1: exactly one; 0: neither. All occupations eligible. | 57 |
| Q035 | Jobs requiring bookkeeping and financial reporting | 2: both listed skills ['bookkeeping', 'financial reporting']; 1: exactly one; 0: neither. All occupations eligible. | 47 |
| Q036 | Jobs requiring copywriting and campaign planning | 2: both listed skills ['copywriting', 'campaign planning']; 1: exactly one; 0: neither. All occupations eligible. | 47 |
| Q037 | remote senior Machine Learning Engineer | 2: exact base title, work_mode=remote, seniority=Mid-Senior level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 8 |
| Q038 | hybrid associate NLP Engineer | 2: exact base title, work_mode=hybrid, seniority=Associate; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 6 |
| Q039 | remote entry level MLOps Engineer | 2: exact base title, work_mode=remote, seniority=Entry level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 4 |
| Q040 | onsite senior Python Backend Developer | 2: exact base title, work_mode=onsite, seniority=Mid-Senior level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 4 |
| Q041 | hybrid director Data Engineer | 2: exact base title, work_mode=hybrid, seniority=Director; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 1 |
| Q042 | remote associate Product Data Scientist | 2: exact base title, work_mode=remote, seniority=Associate; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 7 |
| Q043 | onsite entry level React Developer | 2: exact base title, work_mode=onsite, seniority=Entry level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 1 |
| Q044 | remote senior Site Reliability Engineer | 2: exact base title, work_mode=remote, seniority=Mid-Senior level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 9 |
| Q045 | hybrid associate Java Software Engineer | 2: exact base title, work_mode=hybrid, seniority=Associate; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 6 |
| Q046 | remote senior Registered Nurse | 2: exact base title, work_mode=remote, seniority=Mid-Senior level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 3 |
| Q047 | onsite associate Staff Accountant | 2: exact base title, work_mode=onsite, seniority=Associate; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 2 |
| Q048 | hybrid entry level Content Marketing Manager | 2: exact base title, work_mode=hybrid, seniority=Entry level; 1: family role satisfying both metadata constraints but different base title; 0: otherwise. | 4 |
