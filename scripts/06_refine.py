"""Second-pass design. Original raw files and November 30 outputs stay reproducible."""
from pathlib import Path
import ast,hashlib,json
import duckdb
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1]
O=R/'output/review';O.mkdir(exist_ok=True)
c=duckdb.connect(str(R/'data/raw/transfermarkt-datasets.duckdb'),read_only=True)
# Reuse the audited temporal joins without executing the earlier script's filters.
tree=ast.parse((R/'scripts/02_build_provisional.py').read_text())
q=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='q' for t in n.targets))
b=c.sql(q).df();b['transfer_date']=pd.to_datetime(b.transfer_date);b['signing_season']=b.transfer_date.dt.year-(b.transfer_date.dt.month<7).astype(int)
s=pd.read_csv(R/'data/raw/supplement_transfers.csv')
s['from_club_id']=pd.to_numeric(np.where(s.dir.eq('in'),s.counter_team_id,s.team_id),errors='coerce')
s['to_club_id']=pd.to_numeric(np.where(s.dir.eq('in'),s.team_id,s.counter_team_id),errors='coerce')
s['signing_season']=s.season
keys=['player_id','from_club_id','to_club_id','signing_season']
inc=s.loc[s.dir.eq('in')].copy();duplicate_rows=int(inc.duplicated(keys,False).sum());inc=inc.loc[~inc.duplicated(keys,False)]
fields=['league','is_loan','is_loan_end','is_free','is_retired','transfer_fee_amnt','player_pos','transfer_id']
b=b.merge(inc[keys+fields],on=keys,how='left',validate='m:1',indicator='supplement_match')
old=pd.read_csv(R/'data/processed/provisional_recruitment.csv',parse_dates=['transfer_date']);old['signing_season']=old.transfer_date.dt.year-(old.transfer_date.dt.month<7).astype(int)
x=old.merge(inc[keys+fields],on=keys,how='left',validate='m:1',indicator=True)
matchaudit={'original_rows':len(old),'matched':int(x._merge.eq('both').sum()),'matched_nonloan':int((x._merge.eq('both')&x.is_loan.eq(False)&x.is_loan_end.eq(False)).sum()),'matched_loan':int((x._merge.eq('both')&x.is_loan.eq(True)).sum()),'unmatched':int(x._merge.eq('left_only').sum()),'ambiguous_supplement_keys_excluded_rows':duplicate_rows}
flow=[]
def apply(mask,label):
 global b
 before=len(b);b=b.loc[mask].copy();flow.append({'step':len(flow)+1,'rule':label,'before':before,'after':len(b),'excluded':before-len(b)})
apply(b.transfer_date.between('2015-07-01','2021-06-30'),'Six complete signing seasons 2015/16 through 2020/21')
apply(b.supplement_match.eq('both'),'Unambiguous player origin destination season corroboration')
apply(b.is_loan.eq(False)&b.is_loan_end.eq(False)&b.is_retired.eq(False),'Supplement identifies non-loan non-return non-retirement')
apply(b.league.isin(['GB1','ES1','L1','IT1','FR1']),'Destination league from transfer-season listing is big five')
apply(b.age.between(18,35),'Age 18 through 35 at signing')
apply(b.club_matches.ge(25)&b.first_year_minutes_share.between(0,1),'At least 25 observed destination matches and valid playing share')
# Audit exclusions BEFORE requiring pre-arrival appearances.
base=b.copy();base['prior_coverage']=base.prior_minutes.notna()
for col in ['source_league','position']:
 a=base.groupby(col,dropna=False).agg(eligible=('player_id','size'),prior_covered=('prior_coverage','sum')).reset_index();a['prior_coverage_rate']=a.prior_covered/a.eligible;a.to_csv(O/f'coverage_by_{col}.csv',index=False)
coverage_profile=base.groupby('prior_coverage').agg(n=('player_id','size'),median_age=('age','median'),median_fee_eur=('acquisition_fee_eur','median')).reset_index();coverage_profile.to_csv(O/'coverage_profile.csv',index=False)
apply(b.prior_minutes.notna(),'Prior domestic league appearance recorded; do not impute missing coverage')
apply(b.future_value_eur.notna(),'Three-year valuation within 180 days before anniversary')
# Transfer-list position rather than latest profile; this is still a source-listed role, not verified tactical history.
pos={'GK':'Goalkeeper','CB':'Centre-back','LB':'Full-back','RB':'Full-back','DM':'Central midfield','CM':'Central midfield','AM':'Attacking midfield','LW':'Winger','RW':'Winger','CF':'Striker','SS':'Striker','LM':'Wide midfield','RM':'Wide midfield'}
b['position_group']=b.player_pos.map(pos).fillna('Other')
b['source_league']=b.source_league.fillna('UNOBSERVED');b['destination_league']=b.league
b['sporting_success']=(b.first_year_minutes_share>=.5).astype(int)
b['valuation_change_eur']=b.future_value_eur-b.signing_value_eur
b['fee_difference_eur']=b.acquisition_fee_eur-b.transfer_fee_amnt
# Buying-club strength only from games dated BEFORE arrival.
clubgames=c.sql("""select home_club_id club_id,date,case when home_club_goals>away_club_goals then 3 when home_club_goals=away_club_goals then 1 else 0 end points from games where competition_type='domestic_league' and home_club_goals is not null and away_club_goals is not null union all select away_club_id,date,case when away_club_goals>home_club_goals then 3 when away_club_goals=home_club_goals then 1 else 0 end from games where competition_type='domestic_league' and home_club_goals is not null and away_club_goals is not null""").df()
strength=[]
for row in b.itertuples():
 z=clubgames.loc[clubgames.club_id.eq(row.to_club_id)&clubgames.date.lt(row.transfer_date)&clubgames.date.ge(row.transfer_date-pd.Timedelta(days=365))]
 ppg=float(z.points.mean()) if len(z)>=20 else np.nan
 strength.append((len(z),ppg,'Unobserved' if np.isnan(ppg) else 'High' if ppg>=1.75 else 'Low' if ppg<1.25 else 'Middle'))
b[['buyer_prior_matches','buyer_prior_ppg','buyer_prior_strength']]=pd.DataFrame(strength,index=b.index)
# Check player-appearance completeness for the buying club's observed fixtures.
appcov=c.sql('select cast(game_id as varchar) game_id,player_club_id,count(*) n_players from appearances group by 1,2').df()
g=c.sql("select game_id,date,competition_id,home_club_id,away_club_id from games where competition_type='domestic_league'").df()
postcoverage=[]
for row in b.itertuples():
 gg=g.loc[(g.home_club_id.eq(row.to_club_id)|g.away_club_id.eq(row.to_club_id))&g.competition_id.eq(row.destination_league)&g.date.ge(row.transfer_date)&g.date.lt(row.transfer_date+pd.Timedelta(days=365))]
 aa=appcov.loc[appcov.player_club_id.eq(row.to_club_id)]
 cc=gg.merge(aa,on='game_id',how='left',validate='1:1')
 postcoverage.append(float(cc.n_players.ge(11).mean()) if len(cc) else np.nan)
b['post_match_appearance_coverage']=postcoverage
apply(b.post_match_appearance_coverage.ge(.95),'At least 95% of observed club fixtures have 11 or more player appearance records')
# Corroborate possible resale using OUT listings, preserving unknown fees and type uncertainty.
out=s.loc[s.dir.eq('left')].copy();out=out.loc[~out.duplicated(keys,False)]
t=c.sql("select player_id,transfer_date,from_club_id,to_club_id,cast(transfer_fee as double) exit_fee_primary from transfers").df()
t['transfer_date']=pd.to_datetime(t.transfer_date);t['signing_season']=t.transfer_date.dt.year-(t.transfer_date.dt.month<7).astype(int)
t=t.merge(out[keys+['is_loan','is_loan_end','is_free','is_retired','transfer_fee_amnt']],on=keys,how='left',validate='m:1',indicator='exit_type_match')
resale=[]
for row in b.itertuples():
 z=t.loc[t.player_id.eq(row.player_id)&t.from_club_id.eq(row.to_club_id)&t.transfer_date.gt(row.transfer_date)&t.transfer_date.le(row.followup_date)].sort_values('transfer_date')
 # Only the FIRST departure is assessed. Do not jump over an unverified event to manufacture a sale.
 if not len(z):resale.append(('No recorded departure within three years',np.nan,np.nan,None));continue
 first=z.iloc[0]
 if first.exit_type_match!='both':resale.append(('First departure type not corroborated',np.nan,np.nan,str(first.transfer_date.date())));continue
 if bool(first.is_loan) or bool(first.is_loan_end):resale.append(('First departure loan or loan return',np.nan,np.nan,str(first.transfer_date.date())));continue
 if bool(first.is_retired):resale.append(('First departure retirement',np.nan,np.nan,str(first.transfer_date.date())));continue
 fee=first.transfer_fee_amnt
 if pd.isna(fee) and bool(first.is_free):fee=0.0
 if pd.isna(fee):resale.append(('Permanent departure fee unknown',np.nan,np.nan,str(first.transfer_date.date())));continue
 resale.append(('Corroborated permanent first departure with known fee',float(fee),float(fee)-row.acquisition_fee_eur,str(first.transfer_date.date())))
b[['resale_status','resale_fee_eur','observed_fee_surplus_eur','first_departure_date']]=pd.DataFrame(resale,index=b.index)
# Sequential audit IDs are retained for replication; public presentation data omit source player and club IDs.
b=b.sort_values(['transfer_date','player_id','from_club_id','to_club_id']).reset_index(drop=True);b['observation_id']=np.arange(1,len(b)+1)
cols=['observation_id','player_id','transfer_date','signing_season','signing_year','from_club_id','to_club_id','age','acquisition_fee_eur','signing_value_eur','future_value_eur','followup_date','followup_valuation_date','valuation_change_eur','position_group','player_pos','source_league','destination_league','prior_minutes','prior_goals','prior_assists','prior_appearances','post_minutes','club_matches','first_year_minutes_share','sporting_success','buyer_prior_matches','buyer_prior_ppg','buyer_prior_strength','post_match_appearance_coverage','fee_difference_eur','resale_status','resale_fee_eur','observed_fee_surplus_eur','first_departure_date']
b[cols].to_csv(R/'data/processed/review_recruitment.csv',index=False)
pd.DataFrame(flow).to_csv(O/'cohort_flow.csv',index=False)
pd.DataFrame({'status':b.resale_status.value_counts().index,'n':b.resale_status.value_counts().values}).to_csv(O/'resale_coverage.csv',index=False)
rev={'date':'2026-12-07','supplement_url':'https://raw.githubusercontent.com/d2ski/football-transfers-data/88ffbc211f665e81da9b32f2f7353f3aed14258b/dataset/transfers.csv','supplement_sha256':hashlib.sha256((R/'data/raw/supplement_transfers.csv').read_bytes()).hexdigest(),'supplement_rows':len(s),'supplement_license':'No explicit license found in repository listing; unresolved for redistribution','matching_audit':matchaudit,'n':len(b),'unique_players':int(b.player_id.nunique()),'prior_coverage_eligible':len(base),'prior_coverage_missing':int((~base.prior_coverage).sum()),'source_unobserved':int(b.source_league.eq('UNOBSERVED').sum()),'fee_disagreement_count':int(b.fee_difference_eur.abs().gt(1).sum()),'post_coverage_min':float(b.post_match_appearance_coverage.min()),'resale_status':b.resale_status.value_counts().to_dict(),'financial_decision':'Primary numeric target remains three-year market valuation. Actual fee surplus is a selective supplementary description only, not profit or an unconditional return model.'}
(O/'design_audit.json').write_text(json.dumps(rev,indent=2));print(json.dumps(rev,indent=2))
(R/'documentation/review_decisions.md').write_text('# December 7 design decisions\n\n'+json.dumps(rev,indent=2)+'\n\nKnown recorded positive fees are used, not zero-coded values. Raw source files remain unchanged. Supplemental matching is exact on player, origin club, destination club and season; ambiguous supplemental keys excluded. Complete six-season window avoids presenting the partial 2021/22 supplemental release as full coverage. Position comes from transfer-list role, but its historical tactical accuracy is not independently verified. No position term is used in prediction because strict recruitment-time validity is uncertain. The destination league is observed in the transfer-season listing, not inferred as a predictor from future matches. Buying-club strength uses pre-arrival results only. Primary fees are retained when sources disagree and the disagreement is counted. No currency mixing. Resale analysis assesses first departure only; loans and uncorroborated types are not counted as sales. Missing exit fees are not zero. Transfer fee surplus excludes wages, agent fees, loan income, clauses and acquisition amortization; it is not total profit.\n')
