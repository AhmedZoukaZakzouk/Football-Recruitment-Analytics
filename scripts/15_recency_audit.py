from pathlib import Path
import urllib.request,json,hashlib,concurrent.futures,ast,unicodedata,re
import pandas as pd
import duckdb
R=Path(__file__).resolve().parents[1];O=R/'documentation/recency_review';raw=R/'data/raw/eordo_recency';raw.mkdir(exist_ok=True)
repo='eordo/transfermarkt-data';commit='a4541cc607575c9c4b82103cbd742147b5d52538'
paths=[f'{l}/{y}.csv' for l in ['premier_league','laliga','bundesliga','serie_a','ligue_1'] for y in [2020,2021,2022,2023]]
known_manifest=O/'source_manifest.json'
expected_sources={x['path']:x['sha256'] for x in json.loads(known_manifest.read_text())['files']} if known_manifest.exists() else {}
def fetch(path):
 url=f'https://raw.githubusercontent.com/{repo}/{commit}/{path}';p=raw/path;p.parent.mkdir(exist_ok=True)
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
 actual=hashlib.sha256(p.read_bytes()).hexdigest()
 if path in expected_sources:assert actual==expected_sources[path],'Pinned supplemental bytes changed; review before continuing.'
 return {'path':path,'url':url,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:files=list(pool.map(fetch,paths))
(O/'source_manifest.json').write_text(json.dumps({'retrieved':'2026-12-14','commit':commit,'files':files,'status':'Pinned supplement for the 2021/22 and 2022/23 extension. No explicit data license verified. Names used only in source matching.'},indent=2))
s=pd.concat([pd.read_csv(raw/x) for x in paths],ignore_index=True)
c=duckdb.connect(str(R/'data/raw/transfermarkt-datasets.duckdb'),read_only=True)
clubs=c.sql('select club_id,name from clubs').df();clubs['club_id']=pd.to_numeric(clubs.club_id);names=clubs.set_index('club_id').name.to_dict()
def norm(x):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',str(x)).encode('ascii','ignore').decode().lower())
s=s.loc[s.movement.eq('in')].copy();s['buyer_norm']=s.club.map(norm);s['seller_norm']=s.dealing_club.map(norm)
keys=['player_id','season','buyer_norm','seller_norm'];amb=int(s.duplicated(keys,False).sum());s=s.loc[~s.duplicated(keys,False)]
q=next(ast.literal_eval(n.value) for n in ast.parse((R/'scripts/02_build_provisional.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='q' for t in n.targets))
q=q.replace("date '2022-06-30'","date '2023-06-30'")
b=c.sql(q).df();b=b.loc[b.transfer_date.ge('2020-07-01')].copy();b['season']=b.transfer_date.dt.year-(b.transfer_date.dt.month<7).astype(int)
b['buyer_norm']=b.to_club_id.map(names).map(norm);b['seller_norm']=b.from_club_id.map(names).map(norm)
j=b.merge(s[keys+['is_loan','fee','pos','league']],on=keys,how='left',validate='m:1',indicator=True)
j['mature_followup']=j.followup_date.le(pd.Timestamp('2026-06-12'))
result=[];eligible_frames=[]
for y,g in j.groupby('season'):
 matched=g.loc[g._merge.eq('both')];nonloan=matched.loc[matched.is_loan.eq(0)];eligible=nonloan.loc[nonloan.age.between(18,35)&nonloan.club_matches.ge(25)&nonloan.first_year_minutes_share.between(0,1)&nonloan.prior_minutes.notna()&nonloan.future_value_eur.notna()&nonloan.mature_followup]
 eligible_frames.append(eligible.copy())
 result.append({'season':int(y),'primary_positive_fee':len(g),'exact_match':len(matched),'corroborated_nonloan':len(nonloan),'otherwise_model_eligible_before_postcoverage':len(eligible),'nonloan_mature':int(nonloan.mature_followup.sum()),'fee_disagreement_gt1':int((nonloan.fee-nonloan.acquisition_fee_eur).abs().gt(1).sum())})
all_eligible=pd.concat(eligible_frames,ignore_index=True);all_eligible['candidate_id']=range(len(all_eligible));c.register('extension_candidates',all_eligible[['candidate_id','to_club_id','transfer_date','league']])
coverage=c.sql("""with counts as (select cast(game_id as varchar) game_id,player_club_id,count(*) n from appearances group by 1,2)
select b.candidate_id,avg(case when a.n>=11 then 1.0 else 0.0 end) coverage
from extension_candidates b join games g on (g.home_club_id=b.to_club_id or g.away_club_id=b.to_club_id)
and g.competition_type='domestic_league' and g.competition_id=case b.league when 'Premier League' then 'GB1' when 'Laliga' then 'ES1' when 'Bundesliga' then 'L1' when 'Serie A' then 'IT1' when 'Ligue 1' then 'FR1' end
and g.date>=b.transfer_date and g.date<b.transfer_date+interval '365 days'
left join counts a on a.game_id=cast(g.game_id as varchar) and a.player_club_id=b.to_club_id group by 1""").df()
all_eligible=all_eligible.merge(coverage,on='candidate_id',how='left',validate='1:1')
for item in result:item['passes_postcoverage']=int((all_eligible.season.eq(item['season'])&all_eligible.coverage.ge(.95)).sum())
assert not j.duplicated(['player_id','transfer_date','from_club_id','to_club_id']).any()
report={'commit':commit,'ambiguous_incoming_rows_excluded':amb,'matching':'Player ID + July signing season + exact normalized buyer and seller names; no fuzzy matches. Club-name differences can cause missed matches.','valuation_snapshot_max':'2026-06-12','latest_signing_for_full_three_year_elapsed':'2023-06-12','seasons':result,'scope':'Feasibility audit only. No new signings added to production cohort; Post-match completeness checked; source terms remain open. Published parser marks loan fees, loans and loan ends as loans; comparison uses positive primary fees and matched non-loan rows. This does not prove original-source collection rights.'}
(O/'feasibility.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
# Aggregate unmatched club spellings for audit; no individual names exported.
j.loc[j._merge.eq('left_only')].groupby(['buyer_norm','seller_norm']).size().sort_values(ascending=False).head(25).to_csv(O/'unmatched_club_pairs.csv')
