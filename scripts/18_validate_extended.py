from pathlib import Path
import json,hashlib
import pandas as pd
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'output/extended';d=pd.read_csv(R/'data/processed/extended_recruitment.csv');a=pd.read_csv(O/'analysis_rows.csv');s=json.loads((O/'summary.json').read_text());audit=json.loads((O/'cohort_audit.json').read_text());checks={}
def check(name,condition,fatal=True):
 checks[name]=bool(condition)
 if fatal:assert condition,name
check('1774 rows and 1338 players',len(d)==s['n']==1774 and d.player_id.nunique()==1338)
check('Unique signing keys',not d.duplicated(['player_id','transfer_date','from_club_id','to_club_id']).any())
check('492 new signings and 1282 preserved observations',d.historical_observation_id.notna().sum()==1282 and d.historical_observation_id.isna().sum()==492)
check('Original processed snapshot unchanged',hashlib.sha256((R/'data/processed/review_recruitment.csv').read_bytes()).hexdigest()==audit['retained_old_snapshot_sha256'])
old=pd.read_csv(R/'data/processed/review_recruitment.csv');restored=d.loc[d.historical_observation_id.notna()].sort_values('historical_observation_id');check('Original values retained',all(np.allclose(restored[c],old[c],equal_nan=True) for c in ['player_id','age','acquisition_fee_eur','prior_minutes','future_value_eur','first_year_minutes_share','sporting_success']))
check('Both models use all 1774 processed rows',all(m['n']==len(d) for m in s['models'].values()))
check('Observed targets and prior minutes complete',d[['sporting_success','prior_minutes','future_value_eur']].notna().all().all())
check('Three-year anniversary elapsed by snapshot',pd.to_datetime(d.followup_date).le(pd.Timestamp('2026-06-12')).all())
check('Valuation within preceding 180 days',(pd.to_datetime(d.followup_date)-pd.to_datetime(d.followup_valuation_date)).dt.days.between(0,180).all())
check('Minutes denominator and valid range',np.allclose(d.first_year_minutes_share,d.post_minutes/(90*d.club_matches)) and d.first_year_minutes_share.between(0,1).all())
check('50 percent sporting threshold',(d.sporting_success==d.first_year_minutes_share.ge(.5)).all())
check('Post-fixture appearance coverage',d.post_match_appearance_coverage.ge(.95).all())
check('No names or dates of birth exported',not {'name','player_name','date_of_birth'}.intersection(d.columns))
for t in ['future_value_m','sporting_success']:
 p=a['predicted_'+t];y=a[t];m=s['models'][t]
 check(t+' RMSE independently recomputed',np.isclose(np.sqrt(np.mean((p-y)**2)),m['rmse']))
 check(t+' mean fitted identity',np.isclose(p.mean(),y.mean()))
 if t=='sporting_success':
  cm=pd.crosstab(y,p.ge(.5).astype(int)).reindex(index=[0,1],columns=[0,1],fill_value=0).to_numpy()
  check('Confusion matrix and accuracy',np.array_equal(cm,m['confusion_matrix']) and np.isclose(np.trace(cm)/len(d),m['accuracy']))
  check('Outside-probability count disclosed',((p<0)|(p>1)).sum()==m['outside_count']==10)
 else:check('Negative valuation predictions disclosed',p.lt(0).sum()==m['negative_numeric_predictions']==109)
ar=pd.read_csv(O/'equation_arithmetic.csv');check('Actual-row equation arithmetic',ar.groupby('model').observation_id.nunique().eq(3).all() and all(np.isclose(g.contribution.sum(),g.sum_prediction.iloc[0]) for _,g in ar.groupby(['model','observation_id'])))
sc=pd.read_csv(O/'scenarios.csv');check('Three scenarios within numeric ranges',len(sc)==3 and not sc.outside_numeric_ranges.any())
grp=pd.read_csv(O/'league_position_uncertainty.csv');check('All observed league-position cells',len(grp)==len(a.groupby(['source_label','position_group']))==106 and grp.n.sum()==len(d))
check('Small sample warnings',grp.small_sample.eq(grp.n.lt(30)).all() and grp.small_sample.sum()==84)
check('Sparse resampling warnings',grp.bootstrap_interval_not_informative.sum()==23)
for file in ['fee_band_summary.csv','fee_quartile_summary.csv']:
 f=pd.read_csv(O/file);check(file+' accounting',f.n.sum()==len(d) and f.joint_n.sum()==1773)
page=json.loads((O/'page_data.json').read_text());check('Page data shares current summary',page['summary']==s and len(page['rows'])==1774 and len(page['league_position'])==106)
check('Page rows omit linkage IDs',not {'player_id','from_club_id','to_club_id','player_name','date_of_birth'}.intersection(page['rows'][0]))
check('Required prototype pairs present',len(s['figures'])>=12 and all((O/'figures'/(f['id']+ext)).is_file() for f in s['figures'] for ext in ['.png','.pdf']))
check('Exit assessment scope explicit',d.observed_fee_surplus_eur.notna().sum()==202 and d.loc[d.historical_observation_id.isna(),'observed_fee_surplus_eur'].isna().all() and 'Original 1282' in s['resale']['scope'])
check('Same-source diagnostic 663 rows',len(pd.read_csv(R/'data/processed/extension_common_source_check.csv'))==663)
corr=pd.read_csv(O/'correlations.csv',index_col=0);check('Both targets pass initial correlation screen',all(corr.loc[t,['fee_m','age','prior_minutes_k']].abs().max()>=.2 for t in ['future_value_m','sporting_success']),fatal=False)
check('Main raw database untouched',hashlib.sha256((R/'data/raw/transfermarkt-datasets.duckdb').read_bytes()).hexdigest()=='ba1eff7337b8ca78cb533df0b6eba0d6fc58218e0767460f6770e0b37f5a2113')
m=json.loads((R/'documentation/recency_review/source_manifest.json').read_text());check('New supplemental files match pinned hashes',all(hashlib.sha256((R/'data/raw/eordo_recency'/x['path']).read_bytes()).hexdigest()==x['sha256'] for x in m['files']))
result={'date':'2026-12-14','status':'technical_checks_passed_requirement_review_pending','checks':checks,'requirement_review':{'strict_020_correlation_screen_passed':False,'sporting_target_age_correlation':float(corr.loc['sporting_success','age']),'wording':'Assignment says about 0.2; maximum among current recruitment-time numeric model inputs is 0.194387. Strict threshold failure retained for review; no predictor or row selection undertaken to force a pass.'},'remaining':'Current report/HTML/workbook built in the consolidation stage; student/predictor review, personal postmortem, source reuse questions, Overleaf and public checks remain. These checks do not establish future forecasting accuracy.'};(O/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
