"""Refit the same pre-arrival OLS/LPM specification on the versioned extension."""
from pathlib import Path
import os,runpy,json
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
R=Path(__file__).resolve().parents[1];O=R/'output/extended'
os.environ.update(FOOTBALL_ANALYSIS_OUTPUT='output/extended',FOOTBALL_ANALYSIS_DATA='data/processed/extended_recruitment.csv',FOOTBALL_EXTENDED_REVIEW='1',FOOTBALL_ANALYSIS_DATE='2026-12-14')
runpy.run_path(str(R/'scripts/07_review_analysis.py'))
d=pd.read_csv(O/'analysis_rows.csv');summary=json.loads((O/'summary.json').read_text());old=json.loads((R/'output/review/summary.json').read_text())
# Report all cells, but flag the limits of cluster resampling at small/constant groups.
grp=pd.read_csv(O/'league_position_uncertainty.csv');unique=d.groupby(['source_label','position_group']).player_id.nunique().rename('unique_players').reset_index();grp=grp.merge(unique,on=['source_label','position_group'],how='left',validate='1:1')
grp['small_sample']=grp.n.lt(30);grp['very_small_sample']=grp.n.lt(5);grp['bootstrap_interval_not_informative']=grp.unique_players.lt(2)|grp.success_rate.isin([0,1]);grp['degenerate_bootstrap_interval']=grp.ci_low.eq(grp.ci_high)
extra=d.assign(price_comparison_m=d.future_value_m-d.fee_m).groupby(['source_label','position_group']).agg(value_change_n=('value_change_m','count'),median_price_comparison_m=('price_comparison_m','median')).reset_index()
grp=grp.merge(extra,on=['source_label','position_group'],how='left',validate='1:1')
grp.to_csv(O/'league_position_uncertainty.csv',index=False)
page=json.loads((O/'page_data.json').read_text());page['league_position']=json.loads(grp.to_json(orient='records'));summary['resale']['scope']='Original 1282-row cohort only; exits for 492 additions not assessed.';page['summary']=summary;(O/'summary.json').write_text(json.dumps(summary,indent=2));(O/'page_data.json').write_text(json.dumps(page,allow_nan=False))

# Primary D bands, exact fees, and overall quartiles (equal fee ties stay together).
labels=['Under EUR5m','EUR5–<10m','EUR10–<15m','EUR15–<25m','EUR25–<40m','EUR40–<60m','EUR60m+'];d['fee_band']=pd.cut(d.fee_m,[0,5,10,15,25,40,60,np.inf],labels=labels,right=False)
qs=d.fee_m.quantile([.25,.5,.75]).tolist();d['fee_quartile']=pd.cut(d.fee_m,[-np.inf,*qs,np.inf],labels=['Q1','Q2','Q3','Q4'],right=True)
d['price_comparison_m']=d.future_value_m-d.fee_m
for col in ['fee_band','fee_quartile']:
 t=d.groupby(col,observed=True).agg(n=('observation_id','size'),median_fee_m=('fee_m','median'),success_rate=('sporting_success','mean'),value_change_n=('value_change_m','count'),median_value_change_m=('value_change_m','median'),median_price_comparison_m=('price_comparison_m','median'),joint_n=('combined_success','count'),joint_success_rate=('combined_success','mean'));t.to_csv(O/(col+'_summary.csv'))
# Largest-cell rankings at n>=20/30 are sensitivity views, not replacements for all cells.
for n in [1,20,30]:grp.loc[grp.n.ge(n)].sort_values(['success_rate','n'],ascending=[False,False]).to_csv(O/f'league_position_min_{n}.csv',index=False)
# Same newer source match rule across 2020/21–2022/23 to expose source-dependent scope.
common=pd.read_csv(R/'data/processed/extension_common_source_check.csv');common['fee_m']=common.acquisition_fee_eur/1e6;common['future_value_m']=common.future_value_eur/1e6;common['prior_minutes_k']=common.prior_minutes/1000;cnt=common.source_league.value_counts();common['source_model']=common.source_league.where(common.source_league.map(cnt).ge(30),'OTHER');common_result={}
for target in ['future_value_m','sporting_success']:
 fit=smf.ols(target+' ~ '+summary['formula'],data=common).fit(cov_type='cluster',cov_kwds={'groups':common.player_id});assert int(fit.nobs)==len(common);pred=fit.predict(common);common_result[target]={'n':len(common),'r_squared':float(fit.rsquared),'rmse':float(np.sqrt(np.mean((common[target]-pred)**2))),'numeric_slopes':{k:float(fit.params[k]) for k in ['fee_m','age','prior_minutes_k']}}
age_common=common.assign(age_band=pd.cut(common.age,[17.999,21.999,25.999,29.999,35.001],labels=['18–21','22–25','26–29','30–35']),value_change_m=common.valuation_change_eur/1e6).groupby('age_band',observed=True).agg(n=('player_id','size'),success_rate=('sporting_success','mean'),median_value_change_m=('value_change_m','median'));age_common.to_csv(O/'common_source_age_summary.csv')
comparison={'date':'2026-12-14','historical':{k:old[k] for k in ['n','unique_players','yes_rate','median_value_change_m','combined_rate','models','age_summary']},'expanded':{k:summary[k] for k in ['n','unique_players','yes_rate','median_value_change_m','combined_rate','models','age_summary']},'fee_quartile_boundaries_m':qs,'league_position_cells':len(grp),'small_cells_under30':int(grp.small_sample.sum()),'cells_under5':int(grp.very_small_sample.sum()),'uninformative_resampling_intervals':int(grp.bootstrap_interval_not_informative.sum()),'common_source_check':common_result,'caveats':['Full-sample fit measures are not future validation.','Newer years use a different corroboration source/match rule. Season and source are confounded; the same-source subset is a diagnostic, not a correction.','The 202 known-fee exits belong only to the original cohort; exit follow-up for the 492 additions has not been corroborated.','Report/slides/HTML still need the updated data and user-approved wording integrated.']}
# Full numeric correlation matrix with pairwise counts, excluding linkage IDs and duplicate-unit copies.
numeric=['fee_m','age','prior_minutes_k','prior_goals','prior_assists','prior_appearances','signing_value_eur','future_value_m','value_change_m','post_minutes','club_matches','first_year_minutes_share','sporting_success','combined_success','buyer_prior_matches','buyer_prior_ppg','post_match_appearance_coverage','fee_difference_eur','resale_fee_eur','observed_fee_surplus_eur']
d[numeric].corr().to_csv(O/'full_numeric_correlations.csv');ok=d[numeric].notna().astype(int);(ok.T@ok).to_csv(O/'full_numeric_correlation_pair_counts.csv')
(O/'version_comparison.json').write_text(json.dumps(comparison,indent=2));print(json.dumps(comparison,indent=2))
