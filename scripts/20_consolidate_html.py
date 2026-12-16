from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'scripts/11_review_html.py').read_text()
s=s.replace("O=R/'output/review'","O=R/'output/extended'")
s=s.replace("A=json.loads((O/'design_audit.json').read_text())","A=json.loads((R/'output/review/design_audit.json').read_text())")
s=s.replace('in six historical seasons','with 2015/16–2022/23 signing seasons represented')
s=s.replace('<option>20</option><option>30</option><option>50</option>','<option value="1">All observed groups</option><option>20</option><option>30</option><option>50</option>')
s=s.replace('Each visible cell shows the rate, count and 95% player-cluster interval. Small cells are suppressed, not zero.','All observed groups are shown by default. Counts under 30 are flagged. A resampling interval is not informative for single-player or unanimous-outcome cells. No observed signings is distinct from zero success.')
s=s.replace("rows=D.league_position.filter(r=>r.n>=min&&r.source_label!=='Origin unobserved')","rows=D.league_position.filter(r=>r.n>=min)")
s=s.replace("<br>n=${r.n}<br><small>95% interval ${(r.ci_low*100).toFixed(0)}–${(r.ci_high*100).toFixed(0)}%</small>","<br>n=${r.n}${r.n<30?' · small sample':''}<br><small>${r.bootstrap_interval_not_informative?'Resampling interval uninformative':`95% interval ${(r.ci_low*100).toFixed(0)}–${(r.ci_high*100).toFixed(0)}%`}</small><br><small>Median growth: EUR${r.median_value_change_m===null?'unavailable':r.median_value_change_m.toFixed(2)+'m'}; value minus fee: EUR${r.median_price_comparison_m===null?'unavailable':r.median_price_comparison_m.toFixed(2)+'m'}</small>")
s=s.replace("'<td>Suppressed</td>'","'<td>No observed group / below selected minimum</td>'")
s=s.replace('Prior appearance coverage is absent for {A[\'prior_coverage_missing\']} of {A[\'prior_coverage_eligible\']} otherwise eligible signings; uncovered markets are underrepresented.','In the original eligibility-stage audit, prior appearance coverage is absent for {A[\'prior_coverage_missing\']} of {A[\'prior_coverage_eligible\']} signings. An additional 142 recent-season signings lack prior records before final valuation checks. These stages have different outcome denominators; uncovered markets are underrepresented.')
s=s.replace('The {S[\'resale\'][\'n\']} observed fee-surplus cases are selective.','The {S[\'resale\'][\'n\']} observed fee-surplus cases cover only the original cohort; exits for the 492 additions have not been corroborated.')
s=s.replace('Final review, public links and recording are pending.','The user directed framing and substantive review decisions; final personal review, postmortem and public links are pending. The recorded presentation was waived.')
s=s.replace('December 7, 2026 review draft','December 15, 2026 consolidated review')
s=s.replace('Both ultimately derive from Transfermarkt; matching is corroboration, not an independent fee audit.','<a href="https://github.com/eordo/transfermarkt-data">eordo newer transfer data</a>. All derive from Transfermarkt; matching is corroboration, not an independent fee audit.')
# Assemble exact saved numeric tables rather than typing their values into report text.
insertion='''import pandas as pd
fees=pd.read_csv(O/'fee_band_summary.csv')
ft='<h3>Spending bands and two financial comparisons</h3><div class="tablewrap"><table><tr><th>Fee band</th><th>n</th><th>Contribution</th><th>Median growth EURm</th><th>Median value minus fee EURm</th></tr>'
for r in fees.itertuples():ft+=f'<tr><td>{e(r.fee_band)}</td><td>{r.n}</td><td>{r.success_rate:.1%}</td><td>{r.median_value_change_m:.2f}</td><td>{r.median_price_comparison_m:.2f}</td></tr>'
ft+='</table></div><p>Quartile boundaries are EUR3.9m, EUR9m and EUR18.15m; equal-fee ties stay together. Neither financial comparison measures realized profit.</p>'
body=body.replace('<section id="findings"><h2>What the historical evidence says</h2>','<section id="findings"><h2>What the historical evidence says</h2>'+ft)
coefs=pd.read_csv(O/'model_coefficients.csv');slopes=pd.read_csv(O/'slope_interpretations.csv');modeltext=''
for target,title in [('future_value_m','Valuation equation, EUR million'),('sporting_success','Sporting probability equation')]:
 cc=coefs.loc[coefs.model.eq(target)];v=cc.set_index('term').estimate
 modeltext+=f'<details><summary>{title} and slope interpretations</summary><p>Fitted outcome = {v["Intercept"]:.5f} {v["fee_m"]:+.5f} × fee EURm {v["age"]:+.5f} × age {v["prior_minutes_k"]:+.5f} × prior minutes in thousands + category offsets below. Baselines: Belgium, High buyer prior strength, 2015/16.</p><div class="tablewrap"><table><tr><th>Term</th><th>Estimate</th><th>Player-cluster SE</th></tr>'
 for r in cc.itertuples():modeltext+=f'<tr><td>{e(r.display_term)}</td><td>{r.estimate:.6f}</td><td>{r.cluster_se:.6f}</td></tr>'
 modeltext+='</table></div>'
 for r in slopes.loc[slopes.model.eq(target)].itertuples():modeltext+='<p>'+e(r.interpretation)+'</p>'
 modeltext+='</details>'
body=body.replace('<h3>Three historical hypothetical cases</h3>',modeltext+'<h3>Three historical hypothetical cases</h3>')
body=body.replace('<p><strong>Sources:</strong>','<p>The strongest current numeric recruitment-time correlation with sporting success is age at 0.194, near the assignment’s approximate 0.2 screen. The strict threshold flag is disclosed. Single-source overlap corroborates 171 of 202 original 2020/21 cases, so source and season are partly confounded.</p><p><strong>Research context:</strong> <a href="https://doi.org/10.1016/j.smr.2013.12.006">Herm et al. (2014)</a> examine crowd valuations and transfer fees; <a href="https://doi.org/10.1371/journal.pone.0209362">Matesanz et al. (2018)</a> study transfer activity and sporting performance. Our study uses signing-level historical associations.</p><p><strong>Sources:</strong>')
'''
s=s.replace("css='''",insertion+"\ncss='''",1)
exec(compile(s,str(R/'scripts/11_review_html.py'),'exec'),{'__file__':str(R/'scripts/11_review_html.py'),'__name__':'current_html'})

# Rebuild the full appendix heat map with the page's own JavaScript as well.
import json
p=R/'docs/index.html';out=p.read_text()
box='<article><h3>Full numeric correlation matrix</h3><p>Pairwise observed values; counts vary across fields. Exit measures cover the historical subset. Derived outcomes can correlate mechanically and are not automatically valid predictors.</p><div id="13_full_correlations" class="chart"></div></article>'
out=out.replace('</section><section id="models">',box+'</section><section id="models">')
extra=r"""<script>{let labels=D.full_correlation_labels,t='<table><tr><th>Measure</th>'+labels.map(x=>'<th>'+esc(x)+'</th>').join('')+'</tr>';D.full_correlation.forEach((row,i)=>{t+='<tr><th>'+esc(labels[i])+'</th>';row.forEach(v=>t+=`<td style="background:rgba(${v<0?'174,63,63':'23,74,110'},${Math.abs(v)*.4})">${v.toFixed(2)}</td>`);t+='</tr>'});document.getElementById('13_full_correlations').innerHTML=t+'</table>'}</script>"""
out=out.replace('</body>',extra+'</body>');p.write_text(out)
