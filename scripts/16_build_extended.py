"""Versioned extension approved December 14. Earlier processed files remain unchanged."""
from pathlib import Path
import runpy,json,hashlib
import pandas as pd
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'output/extended';O.mkdir(exist_ok=True)
old_path=R/'data/processed/review_recruitment.csv';old_hash=hashlib.sha256(old_path.read_bytes()).hexdigest()
ns=runpy.run_path(str(R/'scripts/15_recency_audit.py'));c=ns['c'];j=ns['j'];all_eligible=ns['all_eligible'];old=pd.read_csv(old_path,parse_dates=['transfer_date','followup_date','followup_valuation_date'])
key=['player_id','transfer_date','from_club_id','to_club_id']
# Retain source-matched recent candidates, requiring mature follow-up and identical coverage rules.
x=all_eligible.loc[all_eligible.season.ge(2021)&all_eligible.coverage.ge(.95)].copy().reset_index(drop=True)
x['signing_season']=x.season.astype(int);x['destination_league']=x.league.map({'Premier League':'GB1','Laliga':'ES1','Bundesliga':'L1','Serie A':'IT1','Ligue 1':'FR1'})
assert x.destination_league.notna().all()
# The original temporal query used a modal destination inferred from later fixtures.
# It is an exposure denominator only; require agreement with the signing-season source.
# Re-query that field from ns['b'] before source merge to verify denominator consistency.
check=ns['b'][key+['destination_league']].rename(columns={'destination_league':'denominator_league'})
x=x.merge(check,on=key,how='left',validate='1:1')
assert x.destination_league.eq(x.denominator_league).all(),'Source destination disagrees with minutes denominator; review before proceeding.'
x['prior_source_missing']=x.source_league.isna();x['source_league']=x.source_league.fillna('UNOBSERVED')
pos={'GK':'Goalkeeper','CB':'Centre-back','LB':'Full-back','RB':'Full-back','DM':'Central midfield','CM':'Central midfield','AM':'Attacking midfield','LW':'Winger','RW':'Winger','CF':'Striker','SS':'Striker','LM':'Wide midfield','RM':'Wide midfield'}
x['player_pos']=x.pos;x['position_group']=x.pos.map(pos).fillna('Other');x['sporting_success']=x.first_year_minutes_share.ge(.5).astype(int);x['valuation_change_eur']=x.future_value_eur-x.signing_value_eur;x['fee_difference_eur']=x.acquisition_fee_eur-x.fee;x['post_match_appearance_coverage']=x.coverage
x['new_id']=np.arange(len(x));c.register('new_signings',x[['new_id','to_club_id','transfer_date']])
strength=c.sql("""with clubgames as (
 select home_club_id club_id,date,case when home_club_goals>away_club_goals then 3 when home_club_goals=away_club_goals then 1 else 0 end points from games where competition_type='domestic_league' and home_club_goals is not null and away_club_goals is not null
 union all select away_club_id,date,case when away_club_goals>home_club_goals then 3 when away_club_goals=home_club_goals then 1 else 0 end from games where competition_type='domestic_league' and home_club_goals is not null and away_club_goals is not null)
select s.new_id,count(g.points) buyer_prior_matches,case when count(g.points)>=20 then avg(g.points) end buyer_prior_ppg
from new_signings s left join clubgames g on g.club_id=s.to_club_id and g.date<s.transfer_date and g.date>=s.transfer_date-interval '365 days' group by 1""").df()
x=x.merge(strength,on='new_id',how='left',validate='1:1');x['buyer_prior_strength']=np.select([x.buyer_prior_ppg.isna(),x.buyer_prior_ppg.ge(1.75),x.buyer_prior_ppg.lt(1.25)],['Unobserved','High','Low'],default='Middle')
# Do not extrapolate selective old exit findings to a cohort whose exits were not corroborated.
x['resale_status']='Not assessed: newer cohort exit-type corroboration pending';x['resale_fee_eur']=np.nan;x['observed_fee_surplus_eur']=np.nan;x['first_departure_date']=None;x['observation_id']=0
old['historical_observation_id']=old.observation_id;old['transfer_type_source']='d2ski_2021_release';x['historical_observation_id']=np.nan;x['transfer_type_source']='eordo_pinned_2025_26_files'
cols=old.columns.tolist();combined=pd.concat([old,x[cols]],ignore_index=True).sort_values(key).reset_index(drop=True);combined['observation_id']=np.arange(1,len(combined)+1)
assert len(combined)==1774 and len(x)==492
assert not combined.duplicated(key).any()
assert combined.prior_minutes.notna().all() and combined.future_value_eur.notna().all()
assert combined.followup_date.le(pd.Timestamp('2026-06-12')).all()
assert np.allclose(combined.first_year_minutes_share,combined.post_minutes/(90*combined.club_matches))
assert combined.post_match_appearance_coverage.ge(.95).all()
assert not {'name','player_name','date_of_birth'}.intersection(combined.columns)
combined.to_csv(R/'data/processed/extended_recruitment.csv',index=False)
# Link overlap: exact ID/season/normalized club corroboration differs from the old numeric-club join.
a=all_eligible.loc[all_eligible.season.eq(2020)&all_eligible.coverage.ge(.95)];o20=old.loc[old.signing_season.eq(2020)];intersection=o20.merge(a[key],on=key,how='inner',validate='1:1')
common_keys=intersection[key].assign(common_source=True);same=combined.loc[combined.signing_season.ge(2021)].copy();historical_common=combined.merge(common_keys,on=key,how='inner',validate='1:1');same=pd.concat([historical_common,same],ignore_index=True)
same.to_csv(R/'data/processed/extension_common_source_check.csv',index=False)
# Main cohort source/season denominators, not a claim that unmatched moves did not occur.
flow=[]
for year,g in j.loc[j.season.ge(2021)].groupby('season'):
 z=g.loc[g._merge.eq('both')];non=z.loc[z.is_loan.eq(0)];before=non.loc[non.age.between(18,35)&non.club_matches.ge(25)&non.first_year_minutes_share.between(0,1)&non.mature_followup]
 flow.append({'season':int(year),'primary_positive_fee_moves_all_destinations':len(g),'exact_source_matched':len(z),'nonloan':len(non),'age_exposure_mature':len(before),'prior_records':int(before.prior_minutes.notna().sum()),'prior_and_future_value':int((before.prior_minutes.notna()&before.future_value_eur.notna()).sum()),'post_coverage_pass':int(x.signing_season.eq(year).sum())})
pd.DataFrame(flow).to_csv(O/'extension_cohort_flow.csv',index=False)
combined.groupby(['signing_season','transfer_type_source']).size().rename('n').to_csv(O/'cohort_by_season_source.csv')
report={'date':'2026-12-14','old_n':len(old),'added_n':len(x),'n':len(combined),'unique_players':int(combined.player_id.nunique()),'latest_eligible_signing':'2023-06-12','actual_latest_signing':str(combined.transfer_date.max().date()),'raw_valuation_max':'2026-06-12','original_2020_cohort_n':len(o20),'eordo_eligible_2020_n':len(a),'overlap_n':len(intersection),'original_2020_not_corroborated_by_new_match':len(o20)-len(intersection),'common_source_check_n':len(same),'new_fees_disagree_gt1':int(x.fee_difference_eur.abs().gt(1).sum()),'retained_old_snapshot_sha256':old_hash,'old_model_rows_unchanged':True,'exit_supplement_scope':'Known first-exit fee surplus remains assessed only within original 1282-row cohort. Added 492 are not treated as no departure or failure.'}
(O/'cohort_audit.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
assert hashlib.sha256(old_path.read_bytes()).hexdigest()==old_hash
# Preserve B: supplemental prior-coverage comparisons for new seasons, with valid outcome denominators.
before=j.loc[j.season.ge(2021)&j._merge.eq('both')&j.is_loan.eq(0)&j.age.between(18,35)&j.club_matches.ge(25)&j.first_year_minutes_share.between(0,1)&j.mature_followup].copy().reset_index(drop=True)
before['audit_id']=range(len(before));before['prior_coverage']=before.prior_minutes.notna();before['destination_league']=before.league.map({'Premier League':'GB1','Laliga':'ES1','Bundesliga':'L1','Serie A':'IT1','Ligue 1':'FR1'})
c.register('extension_base',before[['audit_id','to_club_id','transfer_date','destination_league']]);coverage=c.sql("""with counts as (select cast(game_id as varchar) game_id,player_club_id,count(*) n from appearances group by 1,2)
select b.audit_id,avg(case when a.n>=11 then 1.0 else 0.0 end) coverage from extension_base b join games g on (g.home_club_id=b.to_club_id or g.away_club_id=b.to_club_id) and g.competition_type='domestic_league' and g.competition_id=b.destination_league and g.date>=b.transfer_date and g.date<b.transfer_date+interval '365 days' left join counts a on a.game_id=cast(g.game_id as varchar) and a.player_club_id=b.to_club_id group by 1""").df()
before=before.merge(coverage,on='audit_id',how='left',validate='1:1');before['usable_sporting']=before.coverage.ge(.95);before['sporting_success']=before.first_year_minutes_share.ge(.5).astype(int);before['value_change_m']=(before.future_value_eur-before.signing_value_eur)/1e6;before['fee_m']=before.acquisition_fee_eur/1e6
selection=[]
for flag,g in before.groupby('prior_coverage'):
 sp=g.loc[g.usable_sporting];v=g.loc[g.value_change_m.notna()];jt=sp.loc[sp.value_change_m.notna()]
 selection.append({'prior_records':'Available' if flag else 'Missing','n':len(g),'median_age':g.age.median(),'median_fee_m':g.fee_m.median(),'sporting_n':len(sp),'success_rate':sp.sporting_success.mean(),'value_change_n':len(v),'median_value_change_m':v.value_change_m.median(),'joint_n':len(jt),'joint_success_rate':(jt.sporting_success.eq(1)&jt.value_change_m.ge(0)).mean()})
pd.DataFrame(selection).to_csv(O/'new_seasons_selection_comparison.csv',index=False)
before.groupby('source_league',dropna=False).agg(eligible=('audit_id','size'),prior_covered=('prior_coverage','sum')).assign(prior_coverage_rate=lambda a:a.prior_covered/a.eligible).to_csv(O/'new_seasons_coverage_by_source_league.csv')
# Coverage chart keeps pre-filter denominators and combines the existing audited stage.
oldcov=pd.read_csv(R/'output/review/coverage_by_source_league.csv').fillna({'source_league':'UNOBSERVED'});newcov=pd.read_csv(O/'new_seasons_coverage_by_source_league.csv').fillna({'source_league':'UNOBSERVED'});cov=pd.concat([oldcov,newcov]).groupby('source_league')[['eligible','prior_covered']].sum();cov['prior_coverage_rate']=cov.prior_covered/cov.eligible;cov.to_csv(O/'coverage_by_source_league.csv')
print('Built extended cohort and coverage supplement')
