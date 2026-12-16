from pathlib import Path
import json,re
import pandas as pd
import fitz
R=Path(__file__).resolve().parents[1];O=R/'output/extended';s=json.loads((O/'summary.json').read_text());pdf=fitz.open(R/'report/current/main.pdf');text='\n'.join(p.get_text() for p in pdf);html=(R/'docs/index.html').read_text();book=json.loads((O/'current_codebook.json').read_text());checks={}
def check(name,value):
 checks[name]=bool(value);assert value,name
refs=next(i for i,p in enumerate(pdf) if p.get_text().startswith('References'))
check('Report main length 10–14 pages',10<=refs<=14)
check('Report current sample stated','1,774' in text and '1,338' in text)
check('Report no unresolved LaTeX references','??' not in text and r'\ref' not in text)
check('13 numbered report figures',len(re.findall(r'Figure \d+:',text))==13)
check('Verified DOI references printed',all(x in re.sub(r'\s+','',text) for x in ['10.1016/j.smr.2013.12.006','10.1371/journal.pone.0209362']))
check('Current codebook covers all processed fields',set(x['variable'] for x in book)==set(pd.read_csv(R/'data/processed/extended_recruitment.csv',nrows=0).columns))
check('Offline report contains 13 chart counterparts',html.count('<article>')==13 and '<img' not in html and '<script src=' not in html)
check('No stale recording requirement in HTML','recording are pending' not in html and 'recorded presentation was waived' in html)
check('Browser controls and mobile checked',json.loads((O/'current_browser_check.json').read_text())['status']=='passed')
result={'status':'consolidated_review_outputs_checked','main_pdf_pages':refs,'total_pdf_pages':len(pdf),'checks':checks,'not_completed':['Student final review and predictor rationale','Personal postmortem ratings and six answers','Source-use and course identifier resolution','Overleaf compilation in student project','GitHub/Pages publication and public fresh-copy test'],'numeric_requirement_flag':json.loads((O/'validation.json').read_text())['requirement_review']};(O/'consolidation_check.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
