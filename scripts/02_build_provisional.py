from pathlib import Path
import duckdb,json
ROOT=Path(__file__).resolve().parents[1]
c=duckdb.connect(str(ROOT/'data/raw/transfermarkt-datasets.duckdb'),read_only=True)
# Transforms are in-memory; the source database is read-only.
q="""
with eligible as (
 select t.player_id,t.transfer_date,t.from_club_id,t.to_club_id,
 cast(t.transfer_fee as double) acquisition_fee_eur,
 cast(t.market_value_in_eur as double) signing_value_eur,
 date_diff('day',p.date_of_birth,t.transfer_date)/365.2425 age,
 p.sub_position position,
 year(t.transfer_date) signing_year,
 t.transfer_date+interval '3 years' followup_date
 from transfers t join players p using(player_id)
 where t.transfer_date between date '2015-07-01' and date '2022-06-30'
 and t.transfer_fee>0 and t.from_club_id!=t.to_club_id
), enriched as (
 select e.*, dest.competition_id destination_league,orig.competition_id source_league,
 fv.date followup_valuation_date,fv.market_value_in_eur future_value_eur,
 prior.prior_minutes,prior.prior_goals,prior.prior_assists,prior.prior_appearances,
 coalesce(post.post_minutes,0) post_minutes, den.club_matches,
 coalesce(post.post_minutes,0)/(den.club_matches*90.0) first_year_minutes_share
 from eligible e
 left join lateral (
 select g.competition_id,count(*) n from games g
 where g.competition_type='domestic_league'
 and (g.home_club_id=e.to_club_id or g.away_club_id=e.to_club_id)
 and g.date>=e.transfer_date and g.date<e.transfer_date+interval '365 days'
 group by 1 order by n desc,1 limit 1
 ) dest on true
 left join lateral (
 select g.competition_id,count(*) n from games g
 where g.competition_type='domestic_league'
 and (g.home_club_id=e.from_club_id or g.away_club_id=e.from_club_id)
 and g.date<e.transfer_date and g.date>=e.transfer_date-interval '365 days'
 group by 1 order by n desc,1 limit 1
 ) orig on true
 left join lateral (
 select v.date,v.market_value_in_eur from player_valuations v
 where v.player_id=e.player_id and v.date<=e.followup_date
 and v.date>=e.followup_date-interval '180 days'
 order by v.date desc limit 1
 ) fv on true
 left join lateral (
 select sum(a.minutes_played) prior_minutes,sum(a.goals) prior_goals,sum(a.assists) prior_assists,count(*) prior_appearances
 from appearances a join games g on cast(a.game_id as varchar)=g.game_id
 where a.player_id=e.player_id and a.date<e.transfer_date
 and a.date>=e.transfer_date-interval '365 days' and g.competition_type='domestic_league'
 ) prior on true
 left join lateral (
 select sum(a.minutes_played) post_minutes from appearances a
 where a.player_id=e.player_id and a.player_club_id=e.to_club_id
 and a.date>=e.transfer_date and a.date<e.transfer_date+interval '365 days'
 and a.competition_id=dest.competition_id
 ) post on true
 left join lateral (
 select count(*) club_matches from games g
 where g.competition_id=dest.competition_id
 and (g.home_club_id=e.to_club_id or g.away_club_id=e.to_club_id)
 and g.date>=e.transfer_date and g.date<e.transfer_date+interval '365 days'
 ) den on true
)
select * from enriched order by transfer_date,player_id,from_club_id,to_club_id
"""
df=c.sql(q).df()
counts=[('Positive fee moves with player match and different clubs',len(df))]
def keep(mask,label):
 global df
 before=len(df);df=df.loc[mask].copy();counts.append((label,len(df)))
keep(df.destination_league.isin(['GB1','ES1','L1','IT1','FR1']),'Destination observed as a big five league')
keep(df.age.between(18,35),'Age 18 to 35 at transfer')
keep(df.position.notna() & df.club_matches.ge(25),'Position known and at least 25 destination league matches observed')
# Null prior appearances are not imputed as zero.
keep(df.prior_minutes.notna(),'At least one prior domestic league appearance recorded')
keep(df.future_value_eur.notna(),'Three-year valuation observed within prior 180 days')
keep(df.first_year_minutes_share.between(0,1),'Valid league minute share')
df['source_league']=df.source_league.fillna('UNOBSERVED')
df['sporting_success']=(df.first_year_minutes_share>=0.5).astype(int)
df['valuation_change_eur']=df.future_value_eur-df.signing_value_eur
mapping={'Goalkeeper':'Goalkeeper','Centre-Back':'Centre-back','Left-Back':'Full-back','Right-Back':'Full-back','Defensive Midfield':'Central midfield','Central Midfield':'Central midfield','Attacking Midfield':'Attacking midfield','Left Winger':'Winger','Right Winger':'Winger','Centre-Forward':'Striker','Second Striker':'Striker','Left Midfield':'Wide midfield','Right Midfield':'Wide midfield'}
df['position_group']=df.position.map(mapping).fillna('Other')
# Names and birth dates never leave the read-only database in this analysis.
df.to_csv(ROOT/'data/processed/provisional_recruitment.csv',index=False)
(ROOT/'output/tables/cohort_flow.json').write_text(json.dumps(counts,indent=2))
(ROOT/'documentation/wrangling_log.md').write_text('# Wrangling log\n\nProvisional design choices made under the user’s authorization to proceed autonomously. These do not establish a final viability pass.\n\n| Step | Rule | Rows before | Rows after | Script |\n|---|---|---:|---:|---|\n'+ '\n'.join(f'| {i} | {label} | {counts[i-1][1] if i else 175165} | {n} | 02_build_provisional.py |' for i,(label,n) in enumerate(counts))+'\n\nDerived variables: age from birth date; signing_year; follow-up three years after transfer; first_year_minutes_share = buying-club league minutes over first 365 days / (90 times observed buying-club games in its modal domestic league); sporting_success = share >= 0.50. This threshold is a practical draft and requires sensitivity checks. Signing price is observed fee, not necessarily permanent acquisition cost. Null prior appearance totals are excluded, not changed to zero. Zero post minutes are used only when destination games are observed; incomplete player coverage can still create false zeros.\n\nSource league is modal origin-club domestic competition during the prior 365 days, based on matches; UNOBSERVED means missing coverage, not a league. Destination league is modal buying-club domestic competition in the following 365 days; it is used for sample definition and known destination context, not as a strictly historical predictor. Position is the latest profile field, not verified historical position. No missing outcomes imputed.\n')
print(json.dumps({'flow':counts,'rows':len(df),'players':df.player_id.nunique(),'sporting_yes':int(df.sporting_success.sum()),'source_missing':int((df.source_league=='UNOBSERVED').sum())},indent=2))
