"""Supplementary selection audit approved December 14, after reviewing the draft.
Does not impute prior minutes or change the primary sample/models.
"""
from pathlib import Path
import ast,json
import pandas as pd
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'output/decision_review';O.mkdir(exist_ok=True)
# Reuse the exact current eligibility rules through the pre-coverage exclusion stage.
p=R/'scripts/06_refine.py';tree=ast.parse(p.read_text());body=[]
for node in tree.body:
 if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='apply' and 'Prior domestic league appearance recorded' in ast.unparse(node):break
 body.append(node)
ns={'__file__':str(p),'__name__':'selection_audit'};exec(compile(ast.Module(body=body,type_ignores=[]),str(p),'exec'),ns)
b=ns['base'].copy().reset_index(drop=True);b['audit_id']=np.arange(len(b));c=ns['c'];c.register('audit_base',b)
cv=c.sql("""with counts as (select cast(game_id as varchar) game_id,player_club_id,count(*) n from appearances group by 1,2)
select b.audit_id,avg(case when a.n>=11 then 1.0 else 0.0 end) coverage
from audit_base b join games g on (g.home_club_id=b.to_club_id or g.away_club_id=b.to_club_id)
and g.competition_type='domestic_league' and g.competition_id=b.league
and g.date>=b.transfer_date and g.date<b.transfer_date+interval '365 days'
left join counts a on a.game_id=cast(g.game_id as varchar) and a.player_club_id=b.to_club_id group by 1""").df()
b=b.merge(cv,on='audit_id',how='left',validate='1:1');b['usable_sporting']=b.coverage.ge(.95);b['sporting_success']=(b.first_year_minutes_share>=.5).astype(int)
b['value_change_m']=(b.future_value_eur-b.signing_value_eur)/1e6;b['price_comparison_m']=(b.future_value_eur-b.acquisition_fee_eur)/1e6
b['fee_m']=b.acquisition_fee_eur/1e6
summ=[]
for flag,g in b.groupby('prior_coverage'):
 sp=g.loc[g.usable_sporting];val=g.loc[g.value_change_m.notna()];joint=sp.loc[sp.value_change_m.notna()]
 summ.append({'prior_records':'Available' if flag else 'Missing','n':len(g),'median_age':g.age.median(),'median_fee_m':g.fee_m.median(),'usable_sporting_n':len(sp),'sporting_success_rate':sp.sporting_success.mean(),'valuation_change_n':len(val),'median_value_change_m':val.value_change_m.median(),'median_price_comparison_m':g.price_comparison_m.median(),'joint_n':len(joint),'joint_success_rate':((joint.sporting_success==1)&joint.value_change_m.ge(0)).mean(),'model_eligible_n':int((g.usable_sporting&g.future_value_eur.notna()&g.prior_coverage).sum())})
summary=pd.DataFrame(summ);summary.to_csv(O/'selection_comparison.csv',index=False)
assert len(b)==1967 and (~b.prior_coverage).sum()==674
assert int((b.prior_coverage&b.future_value_eur.notna()&b.usable_sporting).sum())==1282
# Transfer-list role is available for both coverage groups; never use latest profile role here.
for col in ['player_pos','league']:
 tab=b.groupby(['prior_coverage',col],dropna=False).agg(n=('audit_id','size'),median_age=('age','median'),median_fee_m=('fee_m','median')).reset_index();tab.to_csv(O/f'selection_by_{col}.csv',index=False)
core=pd.read_csv(R/'data/processed/review_recruitment.csv');core['fee_m']=core.acquisition_fee_eur/1e6
bins=[0,5,10,15,25,40,60,float('inf')];labels=['Under EUR5m','EUR5–<10m','EUR10–<15m','EUR15–<25m','EUR25–<40m','EUR40–<60m','EUR60m+']
core['fee_band']=pd.cut(core.fee_m,bins=bins,labels=labels,right=False)
fee=core.groupby('fee_band',observed=True).agg(n=('player_id','size'),success_rate=('sporting_success','mean'),median_fee_m=('fee_m','median'),median_value_change_eur=('valuation_change_eur','median'));fee.to_csv(O/'fee_bands_D.csv')
result={'date':'2026-12-14','timing':'Supplementary analysis selected after viewing initial results; not a preregistered expectation.','main_sample_unchanged':True,'comparison':summary.to_dict('records'),'caveats':['Prior-available group is the 1293 at the exclusion stage, not the final 1282; each outcome uses its stated denominator.','Sporting outcomes require the same >=95% observed-fixture appearance check as the main sample. Valuation summaries require the relevant values, independent of sporting coverage.','These comparisons diagnose selection differences; they do not correct bias or identify missing players as zero-minute players.','Both publishers derive from Transfermarkt; source agreement is not independent validation.']}
(O/'selection_review.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
