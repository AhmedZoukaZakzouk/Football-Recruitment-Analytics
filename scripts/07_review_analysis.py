from pathlib import Path
import json,os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];O=R/os.environ.get('FOOTBALL_ANALYSIS_OUTPUT','output/review');F=O/'figures';F.mkdir(parents=True,exist_ok=True)
d=pd.read_csv(R/os.environ.get('FOOTBALL_ANALYSIS_DATA','data/processed/review_recruitment.csv'))
expanded=os.environ.get('FOOTBALL_EXTENDED_REVIEW')=='1'
labels={'GB1':'England','ES1':'Spain','L1':'Germany','IT1':'Italy','FR1':'France','NL1':'Netherlands','BE1':'Belgium','PO1':'Portugal','DK1':'Denmark','TR1':'Turkey','RU1':'Russia','GR1':'Greece','SC1':'Scotland','UKR1':'Ukraine','UNOBSERVED':'Origin unobserved'}
d['source_label']=d.source_league.map(labels).fillna(d.source_league);d['fee_m']=d.acquisition_fee_eur/1e6;d['future_value_m']=d.future_value_eur/1e6;d['prior_minutes_k']=d.prior_minutes/1000;d['value_change_m']=d.valuation_change_eur/1e6
for a,col in [(d.age,'age_band')]:d[col]=pd.cut(a,bins=[17.999,21.999,25.999,29.999,35.001],labels=['18–21','22–25','26–29','30–35'])
d['combined_success']=np.where(d.signing_value_eur.notna(),(d.sporting_success.eq(1)&d.valuation_change_eur.ge(0)).astype(int),np.nan)
# Expectations are recorded as retrospective explanations; they were not preregistered.
counts=d.source_league.value_counts();d['source_model']=d.source_league.where(d.source_league.map(counts).ge(30),'OTHER')
formula='fee_m + age + prior_minutes_k + C(source_model) + C(buyer_prior_strength) + C(signing_season)'
metrics={};models={};coeff=[];slopes=[];term_contributions=[]
for target in ['future_value_m','sporting_success']:
 fit=smf.ols(target+' ~ '+formula,data=d).fit(cov_type='cluster',cov_kwds={'groups':d.player_id});models[target]=fit
 assert int(fit.nobs)==len(d)
 pred=fit.predict(d);d['predicted_'+target]=pred
 influence=fit.get_influence();cooks=influence.cooks_distance[0];hat=influence.hat_matrix_diag
 m={'n':int(fit.nobs),'r_squared':float(fit.rsquared),'rmse':float(np.sqrt(np.mean((pred-d[target])**2))),'mean_prediction':float(pred.mean()),'mean_actual':float(d[target].mean()),'prediction_min':float(pred.min()),'prediction_max':float(pred.max()),'above_cooks_4_over_n':int((cooks>4/len(d)).sum()),'high_leverage_2p_over_n':int((hat>2*len(fit.params)/len(d)).sum()),'negative_numeric_predictions':int((pred<0).sum()) if target=='future_value_m' else None}
 if target=='sporting_success':
  actual=d[target].astype(int);yhat=(pred>=.5).astype(int)
  matrix=[[int(((actual==i)&(yhat==j)).sum()) for j in [0,1]] for i in [0,1]]
  m.update(confusion_matrix=matrix,accuracy=float((actual==yhat).mean()),majority_baseline=float(max(actual.mean(),1-actual.mean())),outside_count=int(((pred<0)|(pred>1)).sum()),outside_share=float(((pred<0)|(pred>1)).mean()),brier=float(np.mean((pred-actual)**2)))
 metrics[target]=m
 ci=fit.conf_int()
 for term,val in fit.params.items():
  coeff.append({'model':target,'term':term,'estimate':float(val),'cluster_se':float(fit.bse[term]),'ci_low':float(ci.loc[term,0]),'ci_high':float(ci.loc[term,1]),'p_value':float(fit.pvalues[term])})
  label=term
  if term=='fee_m': label='Recorded fee per EUR1 million'
  elif term=='age': label='Age per year'
  elif term=='prior_minutes_k': label='Prior league minutes per 1000'
  elif term.startswith('C(source_model)'):
   key=term.split('[T.')[1][:-1];label='Source '+labels.get(key,key)+' versus Belgium'
  elif term.startswith('C(buyer_prior_strength)'):
   key=term.split('[T.')[1][:-1];label='Buyer prior strength '+key+' versus High'
  elif term.startswith('C(signing_season)'):
   key=int(term.split('[T.')[1][:-1]);label=f'Signing season {key}/{str(key+1)[-2:]} versus 2015/16'
  coeff[-1]['display_term']=label
  if term=='Intercept':interp=f'Baseline intercept {val:.4f}; zero age, fee and prior minutes is not a realistic recruit.'
  else:
   scale=100 if target=='sporting_success' else 1;unit='percentage points' if target=='sporting_success' else 'EUR million'
   interp=f'Holding the included predictors fixed, {label.lower()} is associated with {val*scale:.3f} {unit} in the fitted outcome. Association, not causation.'
  slopes.append({'model':target,'term':term,'interpretation':interp})
 influence_df=pd.DataFrame({'observation_id':d.observation_id,'actual':d[target],'fitted':pred,'residual':d[target]-pred,'cooks_distance':cooks,'leverage':hat}).sort_values('cooks_distance',ascending=False)
 influence_df.to_csv(O/f'{target}_diagnostics.csv',index=False)
 (O/f'{target}_model.txt').write_text(fit.summary().as_text())
 # Three observed rows checked by explicit X beta arithmetic.
 for idx in [0,len(d)//2,len(d)-1]:
  terms=fit.model.exog[idx,:]*fit.params.to_numpy();assert np.isclose(terms.sum(),pred.iloc[idx])
  for term,v in zip(fit.params.index,terms):term_contributions.append({'model':target,'observation_id':int(d.observation_id.iloc[idx]),'term':term,'contribution':float(v),'sum_prediction':float(terms.sum()),'actual':float(d[target].iloc[idx])})
pd.DataFrame(coeff).to_csv(O/'model_coefficients.csv',index=False);pd.DataFrame(slopes).to_csv(O/'slope_interpretations.csv',index=False);pd.DataFrame(term_contributions).to_csv(O/'equation_arithmetic.csv',index=False)
# Scenarios differ in known recruitment-time information; not fabricated player observations.
sc=pd.DataFrame([{'case':'Development candidate','fee_m':5.,'age':20.,'prior_minutes_k':1.5,'source_model':'FR1','buyer_prior_strength':'High','signing_season':2019},{'case':'Established starter','fee_m':15.,'age':25.,'prior_minutes_k':2.5,'source_model':'FR1','buyer_prior_strength':'High','signing_season':2019},{'case':'Experienced contributor','fee_m':10.,'age':29.,'prior_minutes_k':3.,'source_model':'FR1','buyer_prior_strength':'High','signing_season':2019}])
for target,fit in models.items():sc['predicted_'+target]=fit.predict(sc)
sc['outside_numeric_ranges']=sc.apply(lambda r:any(r[x]<d[x].min() or r[x]>d[x].max() for x in ['fee_m','age','prior_minutes_k']),axis=1)
sc.to_csv(O/'scenarios.csv',index=False)
# Cluster resampling preserves multiple signing observations from each selected player.
rng=np.random.default_rng(20261207);ids=d.player_id.unique();reps=400
keys=['source_label','position_group'];grp=d.groupby(keys).agg(n=('player_id','size'),success_rate=('sporting_success','mean'),median_fee_m=('fee_m','median'),median_value_change_m=('value_change_m','median'),combined_n=('combined_success','count'),combined_rate=('combined_success','mean')).reset_index()
position=d.groupby('position_group').agg(n=('player_id','size'),success_rate=('sporting_success','mean'),median_minutes_share=('first_year_minutes_share','median')).reset_index()
boot_g=[];boot_p=[]
for _ in range(reps):
 sample=rng.choice(ids,len(ids),replace=True);weights=pd.Series(sample).value_counts();w=d.player_id.map(weights).fillna(0).to_numpy();tmp=d[keys+['sporting_success']].copy();tmp['w']=w;tmp['wy']=w*d.sporting_success
 g=tmp.groupby(keys)[['w','wy']].sum();boot_g.append((g.wy/g.w).reindex(pd.MultiIndex.from_frame(grp[keys])).to_numpy())
 p=tmp.groupby('position_group')[['w','wy']].sum();boot_p.append((p.wy/p.w).reindex(position.position_group).to_numpy())
for frame,arr in [(grp,boot_g),(position,boot_p)]:
 low,high=np.nanquantile(np.array(arr),[.025,.975],axis=0);frame['ci_low']=low;frame['ci_high']=high
for threshold in [.35,.5,.65]:grp[f'rate_{int(threshold*100)}']=d.assign(y=(d.first_year_minutes_share>=threshold).astype(int)).groupby(keys).y.mean().reindex(pd.MultiIndex.from_frame(grp[keys])).to_numpy()
grp['ci_width']=grp.ci_high-grp.ci_low;grp.to_csv(O/'league_position_uncertainty.csv',index=False);position.to_csv(O/'position_summary.csv',index=False)
age=d.groupby('age_band',observed=True).agg(n=('player_id','size'),value_n=('value_change_m','count'),median_value_change_m=('value_change_m','median'),success_rate=('sporting_success','mean'),combined_rate=('combined_success','mean')).reset_index();age['age_band']=age.age_band.astype(str);age.to_csv(O/'age_summary.csv',index=False)
num=['fee_m','age','prior_minutes_k','future_value_m','sporting_success'];corr=d[num].corr();corr.to_csv(O/'correlations.csv')
sensitive=[]
for label,mask in [('All refined rows',np.ones(len(d),dtype=bool)),('Fee sources agree within EUR1',d.fee_difference_eur.abs().le(1)),('Source league observed',d.source_league.ne('UNOBSERVED')),('At most EUR20m fee',d.fee_m.le(20))]:
 z=d.loc[mask];sensitive.append({'sample':label,'n':len(z),'sporting_success_rate':float(z.sporting_success.mean()),'median_value_change_m':float(z.value_change_m.median())})
for t in [.35,.5,.65]:sensitive.append({'sample':f'Minutes threshold {int(t*100)}%','n':len(d),'sporting_success_rate':float(d.first_year_minutes_share.ge(t).mean()),'median_value_change_m':float(d.value_change_m.median())})
pd.DataFrame(sensitive).to_csv(O/'sensitivity.csv',index=False)
res=d.loc[d.observed_fee_surplus_eur.notna()];resale={'n':len(res),'positive_count':int(res.observed_fee_surplus_eur.gt(0).sum()),'positive_rate':float(res.observed_fee_surplus_eur.gt(0).mean()),'median_surplus_m':float(res.observed_fee_surplus_eur.median()/1e6),'mean_surplus_m':float(res.observed_fee_surplus_eur.mean()/1e6),'sample_rule':'Corroborated permanent first departure within three years with known fee; selective, not all signings'}
# One style for all figures; PNGs for slides and PDF versions for report export.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':145,'axes.grid':False})
BLUE='#174A6E';GREEN='#28704A';AMBER='#9A6500'
def plotlabel(p):return p.replace(' ','\n').replace('-', '-\n') if expanded else p.replace(' ','\n')
figures=[]
def finish(name,title,caption):
 plt.suptitle(title,fontsize=12,y=1.01);plt.figtext(.01,-.03,caption,ha='left',fontsize=8);plt.tight_layout()
 for ext in ['png','pdf']:plt.savefig(F/f'{name}.{ext}',bbox_inches='tight')
 plt.close();figures.append({'id':name,'title':title,'caption':caption})
source=f'Source: Transfermarkt via Cariboo, d2ski'+(' and eordo' if expanded else '')+f'; own calculations. n={len(d):,} signings.'
plt.figure(figsize=(6.5,3.8));hist,bins,_=plt.hist(d.fee_m,bins=24,color=BLUE);plt.xlabel('Recorded acquisition fee (EUR million)');plt.ylabel('Signings');finish('01_fee_distribution','Most signings cost less than the highest-fee outliers',source)
plt.figure(figsize=(6.5,3.8));plt.scatter(d.fee_m,d.future_value_m,s=10,alpha=.3,color=BLUE);plt.xlabel('Recorded acquisition fee (EUR million)');plt.ylabel('Three-year market valuation (EUR million)');finish('02_fee_value',f'Fee and later valuation correlate at {corr.loc["fee_m","future_value_m"]:.2f}',source)
plt.figure(figsize=(6.5,3.8));ps=position.position_group.tolist();plt.boxplot([d.loc[d.position_group.eq(p),'first_year_minutes_share'] for p in ps],tick_labels=[plotlabel(p) for p in ps],showfliers=False);plt.ylabel('First-year share of league minutes');finish('03_role_minutes','Playing contribution varies within every role',source+' Outliers omitted only from boxplot display.')
fig,ax=plt.subplots(figsize=(6.5,3.8));x=np.arange(len(position));ax.bar(x,position.success_rate*100,color=GREEN);ax.errorbar(x,position.success_rate*100,yerr=[(position.success_rate-position.ci_low)*100,(position.ci_high-position.success_rate)*100],fmt='none',color='black',capsize=3);ax.set_xticks(x,[plotlabel(p) for p in ps]);ax.set_ylim(0,100);ax.set_ylabel('Sporting success (%)')
for i,r in position.iterrows():ax.text(i,max(r.ci_high*100+2,5),f'n={r.n}',ha='center',fontsize=7)
finish('04_role_success','Role differences come with substantial uncertainty',source+' 95% player-cluster bootstrap intervals; 400 replicates.')
shown=grp.copy() if expanded else grp.loc[(grp.n>=20)&grp.source_label.ne('Origin unobserved')];heat=shown.pivot(index='source_label',columns='position_group',values='success_rate');hcount=shown.pivot(index='source_label',columns='position_group',values='n')
fig,ax=plt.subplots(figsize=((9,max(4.2,len(heat)*.38)) if expanded else (6.5,4.2)));im=ax.imshow(heat.to_numpy()*100,vmin=0,vmax=100,cmap='YlGnBu',aspect='auto');ax.set_xticks(range(len(heat.columns)),[s.replace(' ','\n') for s in heat.columns]);ax.set_yticks(range(len(heat.index)),heat.index)
if expanded:ax.tick_params(axis='x',labelsize=9,rotation=25)

for i in range(len(heat)):
 for j in range(len(heat.columns)):
  if pd.notna(heat.iloc[i,j]):ax.text(j,i,f'{heat.iloc[i,j]:.0%}\nn={hcount.iloc[i,j]:.0f}'+('*' if expanded and hcount.iloc[i,j]<30 else ''),ha='center',va='center',fontsize=7,color='white' if heat.iloc[i,j]>.6 else 'black')
fig.colorbar(im,ax=ax,label='Sporting success (%)');finish('05_league_role','All observed league-role groups; small samples flagged' if expanded else 'Only well-populated league-role cells are displayed',source+(' * n<30; blank = no observed signings, not zero success. See uncertainty table; small groups are not reliable rankings.' if expanded else ' Minimum cell n=20; blank cells are suppressed, not zero.'))
fig,ax=plt.subplots(figsize=(6.5,4.4));im=ax.imshow(corr,vmin=-1,vmax=1,cmap='RdBu_r');nl=['Fee','Age','Prior minutes','Future value','Sporting success'];ax.set_xticks(range(5),nl,rotation=35,ha='right');ax.set_yticks(range(5),nl)
for i in range(5):
 for j in range(5):ax.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center',color='white' if abs(corr.iloc[i,j])>.6 else 'black')
fig.colorbar(im,ax=ax);finish('06_correlation','The targets relate differently to price and age',source+' Correlations do not establish causal effects.')
fig,axs=plt.subplots(1,2,figsize=(6.5,3.8));axs[0].bar(age.age_band,age.success_rate*100,color=GREEN);axs[0].set_ylim(0,100);axs[0].set_ylabel('Sporting success (%)');axs[1].bar(age.age_band,age.median_value_change_m,color=BLUE);axs[1].axhline(0,color='gray',lw=.8);axs[1].set_ylabel('Median valuation change (EUR million)');
for ax in axs:ax.set_xlabel('Age at signing');ax.tick_params(axis='x',rotation=25)
finish('07_age_tradeoff','Age reveals a sporting and valuation trade-off',source+' Valuation change uses signing valuation, not fee or profit.')
plt.figure(figsize=(6.5,3.8));plt.scatter(d.predicted_future_value_m,d.future_value_m,s=10,alpha=.35,color=BLUE);lims=[min(0,float(d.predicted_future_value_m.min())),max(d.future_value_m.max(),d.predicted_future_value_m.max())];plt.plot(lims,lims,'--',color=AMBER);plt.xlabel('Fitted future value (EUR million)');plt.ylabel('Observed future value (EUR million)');finish('08_model_fit','The valuation model leaves sizable individual errors',source+' In-sample fitted versus observed values; dashed line is equality.')
plt.figure(figsize=(6.5,3.8));plt.scatter(d.predicted_future_value_m,d.future_value_m-d.predicted_future_value_m,s=10,alpha=.35,color=BLUE);plt.axhline(0,color=AMBER,ls='--');plt.xlabel('Fitted future value (EUR million)');plt.ylabel('Observed minus fitted value (EUR million)');finish('09_residuals','Large errors remain across the fitted-value range',source+' No influential observations removed.')
plt.figure(figsize=(6.5,3.8));pr=d.predicted_sporting_success;prbins=np.linspace(min(0,pr.min()),max(1,pr.max()),22)
for y,label,color in [(0,'Actual no',BLUE),(1,'Actual yes',GREEN)]:plt.hist(pr[d.sporting_success.eq(y)],bins=prbins,alpha=.55,label=label,color=color)
plt.axvline(.5,color=AMBER,ls='--');plt.xlabel('Fitted sporting probability');plt.ylabel('Signings');plt.legend();finish('10_lpm_probabilities','The sporting model does not cleanly separate outcomes',source+' Probabilities outside 0–1 remain visible; threshold=0.5.')
cov=pd.read_csv(O/'coverage_by_source_league.csv');cov['label']=cov.source_league.map(labels).fillna('Origin unobserved');cov=cov.sort_values('eligible',ascending=False).head(10)
fig,ax=plt.subplots(figsize=(6.5,3.8));ax.barh(cov.label[::-1],cov.prior_coverage_rate[::-1]*100,color=BLUE);ax.set_xlim(0,105);ax.set_xlabel('Eligible signings with prior appearance coverage (%)')
for i,r in enumerate(cov.iloc[::-1].itertuples()):ax.text(r.prior_coverage_rate*100+1,i,f'n={r.eligible}',fontsize=7,va='center')
finish('11_coverage','Prior appearance coverage varies across source markets',f'Source: own inclusion audit before prior-appearance filter. n={len(base) if "base" in globals() else int(cov.eligible.sum())} shown eligible signings; top ten origin groups.')
plt.figure(figsize=(6.5,3.8));res_bins,res_edges,_=plt.hist(res.observed_fee_surplus_eur/1e6,bins=18,color=BLUE);plt.axvline(0,color=AMBER,ls='--');plt.xlabel('Known sale fee minus recorded acquisition fee (EUR million)');plt.ylabel('Selected completed first departures');finish('12_observed_surplus','Observed sale surplus covers a selective minority',f'Source: corroborated non-loan first departures, n={len(res)}. '+('Historical 2015/16–2020/21 cohort only. ' if expanded else '')+'Excludes wages and other costs; not total profit.')
eligiblecells=shown.copy();eligiblecells['interval_width_pp']=eligiblecells.ci_width*100
result={'date':os.environ.get('FOOTBALL_ANALYSIS_DATE','2026-12-07'),'n':len(d),'unique_players':int(d.player_id.nunique()),'yes_count':int(d.sporting_success.sum()),'yes_rate':float(d.sporting_success.mean()),'median_fee_m':float(d.fee_m.median()),'median_future_value_m':float(d.future_value_m.median()),'median_value_change_m':float(d.value_change_m.median()),'value_change_n':int(d.value_change_m.notna().sum()),'combined_n':int(d.combined_success.notna().sum()),'combined_rate':float(d.combined_success.mean()),'models':metrics,'formula':formula,'model_design':'Recruitment-time fee, age, prior minutes, source league, buyer prior strength, signing season. Position intentionally excluded because historical tactical validity is not established.','categorical_baselines':{'source_model':sorted(d.source_model.unique())[0],'buyer_prior_strength':sorted(d.buyer_prior_strength.unique())[0],'signing_season':int(d.signing_season.min())},'scenarios':sc.to_dict('records'),'sensitivity':sensitive,'age_summary':age.to_dict('records'),'resale':resale,'displayed_league_position_cells':len(shown),'median_displayed_ci_width_pp':float(eligiblecells.interval_width_pp.median()),'bootstrap_replicates':reps,'seed':20261207,'figures':figures}
(O/'summary.json').write_text(json.dumps(result,indent=2));d.to_csv(O/'analysis_rows.csv',index=False)
# Script-supplied chart data; embed no source person or club IDs in the public-facing page.
public=['observation_id','age','fee_m','future_value_m','value_change_m','position_group','source_label','destination_league','signing_season','first_year_minutes_share','sporting_success','combined_success','predicted_future_value_m','predicted_sporting_success','observed_fee_surplus_eur']
page={'summary':result,'rows':json.loads(d[public].to_json(orient='records')),'position':position.to_dict('records'),'league_position':json.loads(grp.to_json(orient='records')),'age':age.to_dict('records'),'correlation':corr.to_numpy().tolist(),'correlation_labels':nl,'coverage':json.loads(cov.to_json(orient='records')),'fee_hist':{'counts':hist.astype(int).tolist(),'bins':bins.tolist()},'resale_hist':{'counts':res_bins.astype(int).tolist(),'bins':res_edges.tolist()},'lpm_bins':prbins.tolist()}
(O/'page_data.json').write_text(json.dumps(page,allow_nan=False))
print(json.dumps({k:v for k,v in result.items() if k not in ['figures','scenarios']},indent=2))
