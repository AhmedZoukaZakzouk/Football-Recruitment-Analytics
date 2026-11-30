from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
ROOT=Path(__file__).resolve().parents[1]
df=pd.read_csv(ROOT/'data/processed/provisional_recruitment.csv')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130})
BLUE='#174a6e';GREEN='#28704a';AMBER='#9a6500'
labels={'GB1':'England','ES1':'Spain','L1':'Germany','IT1':'Italy','FR1':'France','NL1':'Netherlands','BE1':'Belgium','PO1':'Portugal','DK1':'Denmark','TR1':'Turkey','RU1':'Russia','GR1':'Greece','SC1':'Scotland','UKR1':'Ukraine','UNOBSERVED':'Origin unobserved'}
df['source_label']=df.source_league.map(labels).fillna(df.source_league)
df['fee_m']=df.acquisition_fee_eur/1e6;df['future_value_m']=df.future_value_eur/1e6;df['prior_minutes_k']=df.prior_minutes/1000
numeric=['fee_m','age','prior_minutes_k','prior_goals','prior_assists','future_value_m','sporting_success']
corr=df[numeric].corr();corr.to_csv(ROOT/'output/tables/correlations.csv')
summary=df.groupby('position_group').agg(n=('player_id','size'),median_fee_m=('fee_m','median'),median_future_value_m=('future_value_m','median'),median_minutes_share=('first_year_minutes_share','median'),success_rate=('sporting_success','mean')).reset_index()
summary.to_csv(ROOT/'output/tables/position_summary.csv',index=False)
lg=df.groupby(['source_label','position_group']).agg(n=('player_id','size'),success_rate=('sporting_success','mean'),median_future_value_m=('future_value_m','median'),median_fee_m=('fee_m','median')).reset_index();lg.to_csv(ROOT/'output/tables/league_position_summary.csv',index=False)
def save(name):
 plt.tight_layout();plt.savefig(ROOT/'output/figures'/name,bbox_inches='tight');plt.close()
plt.figure(figsize=(7,4));plt.hist(df.fee_m,bins=30,color=BLUE);plt.xlabel('Recorded move fee (€ million)');plt.ylabel('Moves');plt.title(f'Recorded fees are strongly right-skewed | n = {len(df):,}');save('01_fee_distribution.png')
plt.figure(figsize=(7,4));plt.scatter(df.fee_m,df.future_value_m,alpha=.3,s=12,color=BLUE);plt.xlabel('Recorded move fee (€ million)');plt.ylabel('Three-year market valuation (€ million)');plt.title(f'Fee and later valuation correlate at {corr.loc["fee_m","future_value_m"]:.2f} | n = {len(df):,}');save('02_fee_future_value.png')
plt.figure(figsize=(8,4));positions=summary.position_group.tolist();plt.boxplot([df.loc[df.position_group==p,'first_year_minutes_share'] for p in positions],tick_labels=[p.replace(' ','\n') for p in positions],showfliers=False);plt.ylabel('First-year share of league minutes');plt.title('Playing contribution varies within every position');save('03_contribution_by_position.png')
fig,ax=plt.subplots(figsize=(8,4));ax.bar(summary.position_group,summary.success_rate*100,color=GREEN);ax.set_ylim(0,100);ax.set_ylabel('Moves meeting 50% minutes threshold (%)');ax.set_xticks(range(len(summary)),[p.replace(' ','\n') for p in summary.position_group]);
for i,r in summary.iterrows():ax.text(i,r.success_rate*100+2,f'n={r.n}',ha='center',fontsize=8)
ax.set_title('Sporting success uses a first-year 50% minutes threshold');save('04_success_by_position.png')
# Suppress groups below 20 instead of presenting unstable league-position rankings.
heat=lg.loc[(lg.n>=20)&(lg.source_label!='Origin unobserved')].pivot(index='source_label',columns='position_group',values='success_rate')
fig,ax=plt.subplots(figsize=(9,5));im=ax.imshow(heat.to_numpy()*100,vmin=0,vmax=100,cmap='YlGnBu',aspect='auto');ax.set_xticks(range(len(heat.columns)),[p.replace(' ','\n') for p in heat.columns]);ax.set_yticks(range(len(heat)),heat.index)
for i in range(len(heat)):
 for j in range(len(heat.columns)):
  v=heat.iloc[i,j]
  if pd.notna(v):ax.text(j,i,f'{v:.0%}',ha='center',va='center',fontsize=8,color='white' if v>.6 else 'black')
fig.colorbar(im,ax=ax,label='Sporting success (%)');ax.set_title('League-position cells shown only with at least 20 moves');save('05_league_position_heatmap.png')
fig,ax=plt.subplots(figsize=(8,6));im=ax.imshow(corr,vmin=-1,vmax=1,cmap='RdBu_r');names=['Fee','Age','Prior minutes','Prior goals','Prior assists','Future value','Sporting success'];ax.set_xticks(range(7),names,rotation=45,ha='right');ax.set_yticks(range(7),names)
for i in range(7):
 for j in range(7):ax.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center',fontsize=8,color='white' if abs(corr.iloc[i,j])>.6 else 'black')
fig.colorbar(im,ax=ax);ax.set_title(f'Correlation screen | n = {len(df):,} for every pair');save('06_correlation_heatmap.png')
by_year=df.groupby('signing_year').agg(n=('player_id','size'),success_rate=('sporting_success','mean')).reset_index();by_year.to_csv(ROOT/'output/tables/year_summary.csv',index=False)
plt.figure(figsize=(7,4));plt.plot(by_year.signing_year,by_year.success_rate*100,marker='o',color=GREEN);plt.ylim(0,100);plt.xlabel('Calendar year of move');plt.ylabel('Sporting success (%)');plt.title('Cohorts differ in measured playing contribution');save('07_success_by_year.png')
# Explicit predictor choice; no automatic selection, no train/test split.
# Combine sparse origin leagues for estimation only; descriptive data preserve original categories.
counts=df.source_league.value_counts();df['model_source']=df.source_league.where(df.source_league.map(counts)>=30,'OTHER')
base='fee_m + age + prior_minutes_k + C(position_group) + C(model_source) + C(destination_league) + C(signing_year)'
models={};coeff=[]
for target in ['future_value_m','sporting_success']:
 m=smf.ols(target+' ~ '+base,data=df).fit(cov_type='cluster',cov_kwds={'groups':df.player_id})
 assert int(m.nobs)==len(df)
 pred=m.predict(df)
 metrics={'n':int(m.nobs),'r_squared':float(m.rsquared),'rmse':float(np.sqrt(np.mean((pred-df[target])**2))),'formula':target+' ~ '+base,'standard_errors':'clustered by player; descriptive full-sample fit'}
 if target=='sporting_success':
  metrics.update(accuracy=float(np.mean((pred>=.5)==df[target])),majority_baseline=float(max(df[target].mean(),1-df[target].mean())),outside_0_1=int(((pred<0)|(pred>1)).sum()),brier=float(np.mean((pred-df[target])**2)))
 models[target]=metrics
 for term in m.params.index:coeff.append({'model':target,'term':term,'coefficient':m.params[term],'se':m.bse[term],'p':m.pvalues[term]})
 (ROOT/'output/tables'/f'{target}_model.txt').write_text(m.summary().as_text())
 df['predicted_'+target]=pred
pd.DataFrame(coeff).to_csv(ROOT/'output/tables/model_coefficients.csv',index=False)
scenario=df.iloc[[0]].copy();scenario['fee_m']=10;scenario['age']=23;scenario['prior_minutes_k']=2;scenario['position_group']='Central midfield';scenario['model_source']='FR1';scenario['destination_league']='GB1';scenario['signing_year']=2021
# Named hypothetical profile rather than an identifiable player.
scen={}
for target in models:
 m=smf.ols(target+' ~ '+base,data=df).fit();scen[target]=float(m.predict(scenario).iloc[0])
sensitivity=[{'threshold':x,'n':len(df),'success_count':int((df.first_year_minutes_share>=x).sum()),'success_rate':float((df.first_year_minutes_share>=x).mean())} for x in [.35,.5,.65]]
result={'n':len(df),'unique_players':int(df.player_id.nunique()),'sporting_success_count':int(df.sporting_success.sum()),'sporting_success_rate':float(df.sporting_success.mean()),'median_fee_m':float(df.fee_m.median()),'median_future_value_m':float(df.future_value_m.median()),'models':models,'scenario':{'profile':'Age 23; fee €10m; prior league minutes 2000; central midfield; France to England; 2021 move','estimates':scen},'sensitivity':sensitivity,'labels':labels}
(ROOT/'output/tables/analysis_summary.json').write_text(json.dumps(result,indent=2));pd.DataFrame(sensitivity).to_csv(ROOT/'output/tables/threshold_sensitivity.csv',index=False)
cols=['age','fee_m','future_value_m','first_year_minutes_share','sporting_success','position_group','source_label','destination_league','signing_year']
(ROOT/'output/tables/page_data.json').write_text(json.dumps({'rows':df[cols].round(5).to_dict('records'),'summary':result,'position_summary':summary.round(5).to_dict('records'),'league_position':lg.round(5).to_dict('records'),'correlations':corr.round(5).values.tolist(),'correlation_labels':names,'year_summary':by_year.round(5).to_dict('records')},allow_nan=False))
print(json.dumps(result,indent=2))
