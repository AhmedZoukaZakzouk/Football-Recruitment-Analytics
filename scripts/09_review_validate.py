from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1];O=R/'output/review'
d=pd.read_csv(R/'data/processed/review_recruitment.csv');a=pd.read_csv(O/'analysis_rows.csv');s=json.loads((O/'summary.json').read_text());page=json.loads((O/'page_data.json').read_text())
checks={}
def check(name,value):
 checks[name]=bool(value)
 assert value,name
check('1282 rows and 1009 unique players',len(d)==s['n']==1282 and d.player_id.nunique()==1009)
check('Unique signing keys',not d.duplicated(['player_id','transfer_date','from_club_id','to_club_id']).any())
check('Six complete signing seasons',d.transfer_date.between('2015-07-01','2021-06-30').all())
check('Positive known fees',(d.acquisition_fee_eur>0).all())
check('One-player minutes denominator',np.allclose(d.first_year_minutes_share,d.post_minutes/(90*d.club_matches)))
check('Sporting threshold',np.array_equal(d.sporting_success,(d.first_year_minutes_share>=.5).astype(int)))
check('Observed fixture appearance coverage',(d.post_match_appearance_coverage>=.95).all())
check('Future valuation before anniversary',((pd.to_datetime(d.followup_date)-pd.to_datetime(d.followup_valuation_date)).dt.days.between(0,180)).all())
check('Both models fit every processed row',all(x['n']==len(d) for x in s['models'].values()))
check('No missing model predictions',a[['predicted_future_value_m','predicted_sporting_success']].notna().all().all())
for target in ['future_value_m','sporting_success']:
 pred=a['predicted_'+target];actual=a[target];m=s['models'][target]
 check(target+' RMSE',np.isclose(np.sqrt(np.mean((pred-actual)**2)),m['rmse']))
 check(target+' mean fitted identity',np.isclose(pred.mean(),actual.mean()))
 if target=='sporting_success':
  cm=pd.crosstab(actual,(pred>=.5).astype(int)).reindex(index=[0,1],columns=[0,1],fill_value=0).to_numpy()
  check('Confusion matrix and accuracy',np.array_equal(cm,m['confusion_matrix']) and np.isclose(np.trace(cm)/len(d),m['accuracy']))
  check('Eight unbounded probabilities',int(((pred<0)|(pred>1)).sum())==m['outside_count']==8)
 else:check('65 negative valuation predictions retained',int((pred<0).sum())==m['negative_numeric_predictions']==65)
ar=pd.read_csv(O/'equation_arithmetic.csv')
check('Equation arithmetic for three actual rows per model',all(np.isclose(x.contribution.sum(),x.sum_prediction.iloc[0]) for _,x in ar.groupby(['model','observation_id'])) and ar.groupby('model').observation_id.nunique().eq(3).all())
check('Three scenarios and all numeric ranges',len(s['scenarios'])==3 and all(a[k].min()<=r[k]<=a[k].max() for r in s['scenarios'] for k in ['age','fee_m','prior_minutes_k']))
c=pd.read_csv(O/'correlations.csv',index_col=0)
check('Both targets pass correlation screen',all(c.loc[t,['fee_m','age','prior_minutes_k']].abs().max()>=.2 for t in ['future_value_m','sporting_success']))
check('Selected known-fee exits only',int(d.observed_fee_surplus_eur.notna().sum())==s['resale']['n']==202)
check('All 12 figure PNG and PDF pairs',len(s['figures'])==12 and all((O/'figures'/(f['id']+ext)).exists() for f in s['figures'] for ext in ['.png','.pdf']))
check('Page uses same summary and rows',page['summary']==s and len(page['rows'])==len(d))
check('No linkage IDs or names in page rows',not {'player_id','from_club_id','to_club_id','name','date_of_birth'}.intersection(page['rows'][0]))
html=(R/'docs/index.html').read_text()
check('Offline chart reconstruction',html.count('<article')==12 and '<img' not in html and '<script src' not in html)
result={'date':'2026-12-07','status':'passed','checks':checks,'browser_checks':'Desktop/mobile, controls, empty state, no remote requests or JS errors checked separately.','limitations':'In-sample checks, not future forecast validation. Rights, publication, Overleaf and recording remain pending.'}
(O/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
