"""Build de-identified data.json for the CHAI Product Download Dashboard.

Reads the gated-submission exports from ~/Downloads, drops all PII
(email, firstName, lastName), normalizes assetUrl -> product/family,
and writes aggregated counts + timestamps to data.json.

Add new export filenames to `csvs` / `xlsxs` and re-run:
    python3 build_data.py
"""
import csv, openpyxl, json, os
from collections import defaultdict, Counter
from datetime import datetime

SRC=os.path.expanduser('~/Downloads')
csvs=['latest-gated-submissions-2026-03-17.csv','latest-gated-submissions-2026-04-02.csv',
'latest-gated-submissions-2026-04-21.csv','latest-gated-submissions-2026-05-04.csv',
'latest-gated-submissions-2026-05-26.csv']
xlsxs=['latest-gated-submissions-2026-06-08.xlsx','latest-gated-submissions-2026-06-29 1.xlsx',
'Product Download Stats/latest-gated-submissions-2026-07-14.xlsx']

GENERATED='2026-07-14'

rows=[]
for f in csvs:
    with open(os.path.join(SRC,f), newline='', encoding='utf-8') as fh:
        for r in csv.DictReader(fh): rows.append(r)
for f in xlsxs:
    wb=openpyxl.load_workbook(os.path.join(SRC,f), read_only=True); ws=wb.active
    it=ws.iter_rows(values_only=True); hdr=list(next(it))
    for vals in it: rows.append(dict(zip(hdr, vals)))

# dedupe on (email, assetUrl, timestamp)
seen=set(); uniq=[]
for r in rows:
    k=(r.get('email'), r.get('assetUrl'), str(r.get('timestamp')))
    if k in seen: continue
    seen.add(k); uniq.append(r)

def classify(url):
    if not url: return (None,None)
    u=url.strip().lower()
    if 'domain-1-ai-policy' in u or 'domain_1_-_ai_policy' in u:
        return ('Governance: Domain 1 – AI Policy','Governance Framework')
    if 'domain-2-organizational-structure' in u or 'domain_2_-_organizational' in u:
        return ('Governance: Domain 2 – Organizational Structure','Governance Framework')
    if 'domain-3-organizational-resources' in u or 'domain_3_-_organizational' in u:
        return ('Governance: Domain 3 – Organizational Resources','Governance Framework')
    if 'subdomain-4-1' in u or 'subdomain_4.1' in u:
        return ('Governance: Subdomain 4.1 – Responsible AI Lifecycle Mgmt','Governance Framework')
    if 'subdomain-4-2' in u or 'subdomain_4.2' in u:
        return ('Governance: Subdomain 4.2 – Risk & Impact Assessments','Governance Framework')
    if 'subdomain-4-3' in u or 'subdomain_4.3' in u:
        return ('Governance: Subdomain 4.3 – Responsible Data Mgmt & Use','Governance Framework')
    if 'subdomain-4-4' in u or 'subdomain_4.4' in u:
        return ('Governance: Subdomain 4.4 – Third-Party Management','Governance Framework')
    if 'subdomain-4-5' in u or 'subdomain_4.5' in u:
        return ('Governance: Subdomain 4.5 – Education, Training & Feedback','Governance Framework')
    if 'governance-framework' in u or 'ai_governance_framework' in u:
        return ('AI Governance Framework (Overview)','Governance Framework')
    if 'governance.chai.org/introduction' in u:
        return ('Governance Framework – Introduction','Governance Framework')
    if 'responsible-ai-guide' in u:
        return ('Responsible AI Guide – Executive Summary','Responsible AI Guide')
    if 'ruaih' in u or 'jc-chai' in u:
        return ('Joint Commission–CHAI: Responsible Use of AI in Healthcare','Responsible AI Guide')
    if 'impact_report' in u:
        return ('CHAI 2025 Impact Report','Reports')
    if 'risk_categorization_tool' in u:
        return ('Risk Categorization Tool','Tools')
    if 'applied-model-card' in u or 'registry.chai.org' in u:
        return ('Applied Model Card (Registry)','Tools')
    if 'ai_in_medicaid_enrollment' in u:
        return ('AI in Medicaid Enrollment','Medicaid AI Series')
    if 'ai_in_medicaid_adjudication' in u:
        return ('AI in Medicaid Adjudication','Medicaid AI Series')
    if 'implementation_playbook' in u and 'ambient' in u:
        return ('Implementation Playbook: Ambient AI','Implementation Playbooks')
    if 'implementation_playbook' in u:
        return ('Implementation Playbook','Implementation Playbooks')
    if 'clinical_decision_support' in u:
        return ('BPG: Clinical Decision Support','Best Practice Guides')
    if 'general_health_advice_chatbot' in u:
        return ('BPG: General Health Advice Chatbot','Best Practice Guides')
    if 'ehr_information_retrieval' in u:
        return ('BPG: EHR Information Retrieval','Best Practice Guides')
    if 'prior_authorization' in u:
        return ('BPG: Prior Authorization Criteria Matching','Best Practice Guides')
    if 'agentic_ai' in u:
        return ('BPG: Agentic AI','Best Practice Guides')
    if 'wellness_applic' in u:
        return ('BPG: Wellness Applications','Best Practice Guides')
    if 'clinical_trials' in u:
        return ('BPG: Clinical Trials','Best Practice Guides')
    if 'rai-content.chai.org' in u:
        return ('Responsible AI Content (Community)','Responsible AI Guide')
    return ('Other / Uncategorized','Other')

def parse_ts(t):
    if t is None: return None
    if isinstance(t, datetime): return t
    s=str(t).strip()
    try:
        return datetime.fromisoformat(s.replace('Z','+00:00')).replace(tzinfo=None)
    except Exception:
        return None

def clean_org(o):
    if o is None: return None
    s=str(o).strip().strip('"').strip()
    if s=='' or s.lower() in ('none','n/a','na','-','.','test','none '): return None
    return s

records=[]
for r in uniq:
    prod,cat=classify(r.get('assetUrl'))
    if prod is None: continue
    records.append({'product':prod,'category':cat,'org':clean_org(r.get('organization')),'ts':parse_ts(r.get('timestamp'))})

prod_total=Counter(rec['product'] for rec in records)
prod_cat={rec['product']:rec['category'] for rec in records}
cat_total=Counter(rec['category'] for rec in records)

def ym(ts): return ts.strftime('%Y-%m') if ts else 'unknown'
months=sorted({ym(rec['ts']) for rec in records if rec['ts']})
prod_month=defaultdict(lambda: Counter())
for rec in records:
    if rec['ts']: prod_month[rec['product']][ym(rec['ts'])]+=1

daily=Counter(rec['ts'].strftime('%Y-%m-%d') for rec in records if rec['ts'])
days=sorted(daily)
cum=0; cum_series=[]
for d in days:
    cum+=daily[d]; cum_series.append({'date':d,'count':daily[d],'cumulative':cum})

org_total=Counter(rec['org'] for rec in records if rec['org'])
top_orgs=[{'org':o,'count':n} for o,n in org_total.most_common(20)]
no_org=sum(1 for rec in records if not rec['org'])

month_total=Counter(ym(rec['ts']) for rec in records if rec['ts'])
month_orgs=defaultdict(set)
for rec in records:
    if rec['ts'] and rec['org']: month_orgs[ym(rec['ts'])].add(rec['org'])

products=[]
for p,n in prod_total.most_common():
    products.append({'product':p,'category':prod_cat[p],'total':n,'series':[prod_month[p].get(m,0) for m in months]})

categories=[]
for c,n in cat_total.most_common():
    cseries=[sum(prod_month[p].get(m,0) for p in prod_total if prod_cat[p]==c) for m in months]
    categories.append({'category':c,'total':n,'series':cseries})

data={
 'generated': GENERATED,
 'total_downloads': len(records),
 'unique_products': len(prod_total),
 'unique_orgs': len(org_total),
 'date_range': {'start': days[0], 'end': days[-1]},
 'months': months,
 'products': products,
 'categories': categories,
 'daily': cum_series,
 'monthly_totals': [{'month':m,'count':month_total.get(m,0),'orgs':len(month_orgs.get(m,set()))} for m in months],
 'top_orgs': top_orgs,
 'org_not_provided': no_org,
}
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data.json')
with open(out,'w') as f: json.dump(data,f,indent=1)
print("records:",len(records),"| products:",len(products),"| cats:",len(categories),"| orgs:",len(org_total),"| range:",days[0],'->',days[-1])
print("cats:", dict(cat_total))
