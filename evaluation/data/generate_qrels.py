import csv,json,re,hashlib,sys
from pathlib import Path
from collections import Counter
out=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else out/'jobs_catalog.csv'
rows=list(csv.DictReader(src.open(encoding='utf-8')))
assert len(rows)==1294 and len({r['id'] for r in rows})==1294
families=[['Machine Learning Engineer','Applied Machine Learning Engineer','ML Research Engineer'],['AI Engineer','NLP Engineer','Generative AI Engineer'],['MLOps Engineer','ML Infrastructure Engineer','Machine Learning Platform Engineer'],['Backend Engineer','Backend Developer','Python Backend Developer'],['Data Engineer','Data Platform Engineer','Analytics Engineer'],['Data Scientist','Product Data Scientist','Decision Scientist'],['Frontend Developer','UI Engineer','React Developer'],['DevOps Engineer','Site Reliability Engineer','Cloud Infrastructure Engineer'],['Software Engineer','Java Software Engineer','Full Stack Developer'],['Registered Nurse','Clinical Care Coordinator'],['Financial Controller','Staff Accountant'],['Marketing Coordinator','Content Marketing Manager']]
exact=['Machine Learning Engineer','NLP Engineer','MLOps Engineer','Python Backend Developer','Data Engineer','Product Data Scientist','React Developer','Site Reliability Engineer','Java Software Engineer','Registered Nurse','Staff Accountant','Content Marketing Manager']
# Paraphrases: explicit duty evidence, independent of ranking; role family limits scope.
para=[('Investigate unstable training runs and leakage in predictive systems','investigate training instability and data leakage'),('Answer questions using company documents','build question answering systems over internal documents'),('Automate approval and retraining of deployed models','automate retraining pipelines and model release approvals'),('Improve sluggish relational database requests','optimize slow PostgreSQL queries and database schemas'),('Catch malformed records before reporting','detect late or malformed data before it reaches users'),('Estimate future demand with uncertainty','build demand forecasts and quantify their uncertainty'),('Make websites usable with a keyboard and faster to load','improve page load time and keyboard accessibility'),('Investigate outages and prevent repeat failures','lead incident reviews and remove recurring causes of downtime'),('Find race conditions in live applications','diagnose concurrency bugs in production systems'),('Evaluate patient needs and revise treatment plans','assess patients and update their care plans'),('Balance financial accounts and assist auditors','reconcile accounts and support the annual audit'),('Produce customer articles and email publications','write articles and newsletters for customers')]
skills=[['PyTorch','model evaluation'],['Transformers','vector search'],['Docker','MLflow'],['Python','PostgreSQL'],['Spark','Airflow'],['Python','causal inference'],['React','TypeScript'],['Terraform','Kubernetes'],['Java','automated testing'],['patient assessment','infection control'],['bookkeeping','financial reporting'],['copywriting','campaign planning']]
constraints=[('remote','Mid-Senior level','senior'),('hybrid','Associate','associate'),('remote','Entry level','entry level'),('onsite','Mid-Senior level','senior'),('hybrid','Director','director'),('remote','Associate','associate'),('onsite','Entry level','entry level'),('remote','Mid-Senior level','senior'),('hybrid','Associate','associate'),('remote','Mid-Senior level','senior'),('onsite','Associate','associate'),('hybrid','Entry level','entry level')]
queries=[]; judgments=[]; guidelines=[]; counts={}
for s in range(4):
 for i,fam in enumerate(families):
  qid=f'Q{s*12+i+1:03d}'; slice_=['exact_title','semantic_paraphrase','multi_skill','seniority_work_mode'][s]
  if s==0: query=exact[i]; rule=f'2: base title {exact[i]}; 1: other family roles; 0: outside family.'
  elif s==1: query=para[i][0]; rule=f'2: family role and explicit duty "{para[i][1]}"; 1: family role without that duty; 0: outside family.'
  elif s==2: query='Jobs requiring '+' and '.join(skills[i]); rule=f'2: both listed skills {skills[i]}; 1: exactly one; 0: neither. All occupations eligible.'
  else:
   mode,level,word=constraints[i]; query=f'{mode} {word} {exact[i]}'; rule=f'2: exact base title, work_mode={mode}, seniority={level}; 1: family role satisfying both metadata constraints but different base title; 0: otherwise.'
  queries.append(dict(query_id=qid,slice=slice_,query=query)); c=Counter()
  for r in rows:
   role=re.sub(r'^(Junior|Senior|Lead) ','',r['title']); desc=r['job_description'].lower(); duty=desc.split('what you will do:')[-1].split('what you bring:')[0]; skilltext=desc.split('practical knowledge of ')[-1] if 'practical knowledge of ' in desc else ''
   if s==0: grade=2 if role==exact[i] else int(role in fam)
   elif s==1: grade=2 if role in fam and para[i][1].lower() in duty else int(role in fam)
   elif s==2: grade=sum(bool(re.search(r'(?<!\w)'+re.escape(k.lower())+r'(?!\w)',skilltext)) for k in skills[i])
   else: grade=(2 if role==exact[i] else int(role in fam)) if r['work_mode']==mode and r['seniority']==level else 0
   judgments.append(dict(query_id=qid,job_id=r['id'],relevance=grade)); c[grade]+=1
  counts[qid]={'irrelevant':c[0],'partially_relevant':c[1],'highly_relevant':c[2],'relevant':c[1]+c[2]}; guidelines.append(f'| {qid} | {query} | {rule} | {c[2]} |')
assert all(c['highly_relevant'] for c in counts.values()), {k:v for k,v in counts.items() if not v['highly_relevant']}
for name,data in [('queries.csv',queries),('qrels.csv',judgments)]:
 with (out/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
pairs={(r['query_id'],r['job_id']) for r in judgments}; ids={r['id'] for r in rows}
report=dict(total_queries=len(queries),queries_per_slice=dict(Counter(q['slice'] for q in queries)),total_judgments=len(judgments),unique_job_ids=len(ids),duplicate_query_job_pairs=len(judgments)-len(pairs),invalid_job_ids=sum(r['job_id'] not in ids for r in judgments),relevance_distribution=dict(Counter(r['relevance'] for r in judgments)),per_query=counts,queries_with_no_highly_relevant_jobs=[],catalog_sha256=hashlib.sha256(src.read_bytes()).hexdigest())
assert len(pairs)==48*1294 and not report['invalid_job_ids']
(out/'dataset_validation.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'relevance_guidelines.md').write_text('''# Independent synthetic relevance judgments

Generated with ChatGPT before recording from the user-provided synthetic catalog. These are deterministic silver-standard labels, not independently human-annotated gold labels. No retrieval results, model scores or embeddings were used. Every pair is explicitly judged under the following operational rubric. Grade 0 = irrelevant under rubric, 1 = partial, 2 = high. For Recall@10 use grades >=1 as relevant (also report grade-2-only sensitivity if desired). For graded nDCG use gain 2^grade-1. Metadata seniority and work mode are authoritative for explicit constraints; title prefixes are stripped for occupational matching. Skill evidence is limited to the explicit practical-knowledge section. Paraphrases were authored by semantic interpretation of catalog duties; automated matching checks those duty phrases, not the query text. Family mappings are expert-designed proxies and can miss cross-family relevance. Template repetition, narrow occupational coverage and correlated queries limit external validity and bootstrap inference. No exhaustive human semantic review was performed; manually audit samples of all grades before relying on labels. Reproduce with Python 3: `python3 generate_qrels.py /path/to/jobs_catalog.csv`. The source hash is in the validation report. No ranking experiments were run.

## Query-specific rubric

| ID | Query | Rule | Grade 2 count |
|---|---|---|---:|
'''+ '\n'.join(guidelines)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='per_query'},indent=2))
