from pathlib import Path
import json
from docx import Document
from docx.shared import Pt,Inches,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(__file__).resolve().parents[1];S=json.loads((R/'output/review/summary.json').read_text());A=json.loads((R/'output/review/design_audit.json').read_text());C=json.loads((R/'output/review/report_content.json').read_text())
target=R/'Football_Recruitment_Project_Workbook.docx';d=Document(target) if target.exists() else Document()
body=d._element.body
for child in list(body):
 if child.tag!=qn('w:sectPr'):body.remove(child)
for name in ['Normal','Title','Heading 1','Heading 2']:
 d.styles[name].font.name='Calibri';d.styles[name].font.color.rgb=RGBColor.from_string('174A6E' if name.startswith('Heading') else '000000')
d.styles['Normal'].font.size=Pt(10.5);d.styles['Normal'].paragraph_format.space_after=Pt(5)
d.styles['Heading 1'].font.size=Pt(17);d.styles['Heading 2'].font.size=Pt(12)
for sec in d.sections:sec.top_margin=sec.bottom_margin=Inches(.65)
def p(t):return d.add_paragraph(t)
def h(t,i):
 z=d.add_heading(t,1);a=OxmlElement('w:bookmarkStart');a.set(qn('w:id'),str(i));a.set(qn('w:name'),'s'+str(i));z._p.insert(0,a);b=OxmlElement('w:bookmarkEnd');b.set(qn('w:id'),str(i));z._p.append(b)
def table(headers,rows,widths=None):
 t=d.add_table(rows=1,cols=len(headers));t.autofit=False
 widths=widths or ([1.8,4.9] if len(headers)==2 else [1.8,1.4,3.5])
 for rowvals in [headers]+rows:
  row=t.rows[0] if rowvals is headers else t.add_row()
  for j,(cell,text) in enumerate(zip(row.cells,rowvals)):
   cell.text=str(text);cell.width=Inches(widths[j]);pr=cell._tc.get_or_add_tcPr();shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'174A6E' if rowvals is headers else ('F1F5F7' if len(t.rows)%2==0 else 'FFFFFF'));pr.append(shade)
   for para in cell.paragraphs:
    para.paragraph_format.space_after=Pt(4)
    for run in para.runs:
     run.font.size=Pt(10)
     if rowvals is headers:run.bold=True;run.font.color.rgb=RGBColor(255,255,255)
     elif str(text).startswith(('Complete','Built','Checked')):run.font.color.rgb=RGBColor.from_string('28704A')
     elif str(text).startswith(('Open','Review','Pending','Provisional')):run.font.color.rgb=RGBColor.from_string('9A6500')
  trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
  if rowvals is headers:trpr.append(OxmlElement('w:tblHeader'))
 return t
def page():d.add_page_break()
def link(label,url):
 para=p('');a=OxmlElement('w:hyperlink');from docx.opc.constants import RELATIONSHIP_TYPE as RT
 rel=d.part.relate_to(url,RT.HYPERLINK,is_external=True);a.set(qn('r:id'),rel);r=OxmlElement('w:r');t=OxmlElement('w:t');t.text=label;r.append(t);a.append(r);para._p.append(a)
d.add_heading('Football Recruitment Project Workbook',0)
p('Version 5, updated December 7, 2026')
p('Current status: the second analysis and drafting pass is complete for review. The sample is now 1,282 corroborated paid non-loan signings, replacing the earlier 1,547-move prototype. The objective remains a useful squad and financial sustainability; the primary financial measure is estimated value, with selected fee-surplus evidence reported separately.')
p('Completed outputs include 12 report figures, two full-sample linear models with diagnostics and three scenarios, an updated LaTeX report, an offline interactive report, and a 21-slide presentation draft with a 20-minute cue plan. These are review materials, not a claim that external submission checks or personal recording are complete.')
d.add_heading('Contents',1)
sections=['Current statements and scope','Data checks and decisions','Findings and model results','Progress against the requirements','Remaining work and review priorities','Change history and sources']
for i,t in enumerate(sections,1):
 para=p('');a=OxmlElement('w:hyperlink');a.set(qn('w:anchor'),'s'+str(i));r=OxmlElement('w:r');tt=OxmlElement('w:t');tt.text=f'{i:02d}  {t}';r.append(tt);a.append(r);para._p.append(a)
d.add_heading('Status colors',1)
for label,color,desc in [('GREEN','28704A','Built and checked for the current analysis'),('AMBER','9A6500','Open assumption, review or permission question'),('BLUE','174A6E','Current plan and reference material'),('GRAY','65717D','External task or recording not completed')]:
 z=p('');r=z.add_run(label+'  ');r.bold=True;r.font.color.rgb=RGBColor.from_string(color);z.add_run(desc)
p('The main sections show the latest position. The change history preserves earlier choices. The original workbook revisions remain part of the saved version history.')
page();h('Current statements and scope',1)
for key,text in C['statements'].items():d.add_heading(key.title(),2);p(text)
table(['Field','Current definition'],[
('Decision-maker','Sporting director allocating recruitment spending and squad places'),('Population','Corroborated positive-fee non-loan signings into England, Spain, Germany, Italy and France; July 2015 through June 2021; ages 18 to 35 by continuous age cutoff'),('One observation','One signing; 1,282 rows and 1,009 distinct players'),('Sporting window','First 365 days at the buying club; share of available minutes for one player = recorded minutes / (90 × observed league fixtures)'),('Value window','Latest estimated valuation within 180 days before the third signing anniversary'),('Financial interpretation','Future valuation and change from signing valuation; neither is realized profit'),('Supplementary exit measure','Known first permanent-departure fee minus recorded acquisition fee in 202 selected cases'),('Prescriptive scope','Proposal only; no portfolio optimization or live player purchase recommendation')])
page();h('Data checks and decisions',2)
p('Primary source: Cariboo’s Transfermarkt-derived database. Supplement: d2ski’s historical transfer list, with IDs, EUR fees, field positions and loan flags. Both derive from Transfermarkt; cross-publisher agreement is corroboration of records and parsing, not an independent audit of fees.')
table(['Check','Result'],[
('Original draft matching','1,499 of 1,547 draft moves matched; 1,497 non-loan and 2 loan flags; 48 unmatched'),('Complete seasons','Restricted to six complete seasons, 2015/16–2020/21, rather than treating the 2021/22 partial supplement as complete'),('Prior appearance coverage','674 of 1,967 otherwise eligible signings lack prior appearance data; they are excluded, not imputed as zero'),('Subsequent appearance coverage','Require at least 95% of observed buying-club games to have at least 11 player appearance records; retained minimum 97.4%'),('Source league missingness','81 retained signings have unobserved source league'),('Fee disagreement','100 retained fees differ by more than EUR1 across sources; primary fees retained consistently; agreement-only sensitivity reported'),('Predictor timing','Only fee, age, prior minutes, prior source league, prior buyer strength and signing season in models'),('Position','Transfer-list roles drive descriptive segmentation; excluded from prediction because historical tactical validity is unverified')])
d.add_heading('Financial measure decision',2)
p('The unconditional financial outcome remains estimated three-year value. Only 202 first departures can be classified as permanent with known fees; using those as the entire study would select on departure and disclosure and fall below the usual 500-row gate. No-record, loan, unverified-type and missing-fee cases are not assigned zero return. The 202-case fee surplus is supplementary and excludes wages, commissions, clauses, loan income and accounting amortization.')
p('Open source issue: the primary publisher advertises CC0, but original collection terms and supplementary redistribution permission remain unresolved before public release. Source names and birth dates are excluded from analytic reports and the HTML; private join keys still require a course-identifier review before publishing the replication data.')
page();h('Findings and model results',3)
table(['Finding','Evidence'],[
('Immediate contribution','649 of 1,282 signings meet the 50% first-year minutes threshold: 50.6%'),('Age trade-off','Ages 18–21: median valuation growth EUR4.0m and 33.8% sporting success, n=281; ages 30–35: negative EUR4.425m and 80.9%, n=68'),('Joint outcome','30.3% of 1,281 signings with both measures have sporting success plus nonnegative valuation growth; not a profit metric'),('League-position uncertainty','24 cells have n≥20; median 95% success-rate interval width is 34.5 percentage points'),('Selected fee surplus','116 of 202 corroborated known-fee first exits have positive surplus: 57.4%; median EUR2.5m; selected subset only')])
d.add_heading('Required models',2)
table(['Model','Current result'],[
('Valuation OLS','R² 0.490; in-sample RMSE EUR13.41m; all 1,282 rows. 65 negative fitted valuations disclosed, not capped'),('Sporting LPM','R² 0.133; in-sample accuracy 65.3% versus 50.6% majority baseline. Eight probabilities outside 0–1 (0.62%) retained'),('Diagnostics','Actual versus fitted values, residuals, probability distributions, confusion table, influence flags and full coefficient interpretations saved'),('Scenario examples','Three historical profiles, with every model input, numeric-range checks and both predicted outcomes'),('Inference','Player-cluster standard errors and 400 player-cluster bootstrap resamples; these do not fix systematic coverage bias')])
d.add_heading('Practical interpretation',2)
p('Separate development recruits from immediate contributors. Compare roles and budgets before interpreting source leagues. Use the broad value study for scouting questions and the selected exits to motivate a better future profit study. Do not treat raw group ranks as league quality, in-sample fit as forecast accuracy, or a valuation estimate as buyer revenue.')
page();h('Progress against the requirements',4)
table(['Workstream','Status','Remaining review'],[
('Business framing','Review draft complete','Confirm value-proxy language reflects the desired final scope'),('Data sourcing and provenance','Checked with open issues','Original collection terms and supplemental redistribution permission'),('Preparation and codebook','Built','Review selection and documented exclusions'),('Exploratory analysis','Built','12 figures, counts, intervals and sensitivity checks; review interpretations'),('Predictive models','Built','Both OLS-based models on all rows; equations, diagnostics, confusion table and 3 scenarios'),('Static report','Built','LaTeX PDF with 12 main pages before references and appendices; final human number audit and Overleaf compile'),('Interactive report','Built','Single offline file, 12 rebuilt report figures, 3 interactive views and multi-control explorer'),('Presentation','Built','21 editable slides, PDF and 1,200-second cue plan; personal review and rehearsal'),('Reproducibility','Review in progress','Rebuild current pass and compare outputs; public fresh-clone test only after publication'),('Collaboration reflection','Review aid prepared','Evidence worksheet and draft examples need personal verification'),('GitHub and Pages','Pending external step','Create public repository and publish only after review'),('Overleaf','Pending external step','Upload the small source ZIP and verify compilation'),('Recording','Pending personal step','18–22 minutes with face and slides; signed-out link check')],[2.0,1.5,3.2])
p('Green means the current technical draft exists, not that the entire graded component is finally approved. Source, interpretation and submission checks remain distinct from code validation.')
page();h('Remaining work and review priorities',5)
d.add_heading('What the user should review first',2)
for t in ['Business scope: accept the explicit value-and-contribution focus, with selected fee surplus kept separate, or request a different financial target.','Interpretations: check that the age trade-off and cautious source-league conclusions match football judgment and the displayed evidence.','Presentation: review the scenario examples, cues and closing collaboration evidence before rehearsing.','Source and course constraints: resolve permission and identifier wording before public release.','Final submission: account setup and publishing, Overleaf compilation, personal reflection and recording remain last-mile tasks.']:d.add_paragraph(t,style='List Bullet')
d.add_heading('Technical work completed without routine approvals',2)
p('Supplemental exact matching, complete-season restriction, non-loan screening, appearance-coverage audit, financial measure decision, safer model inputs, cluster intervals, diagnostics, scenarios, report drafting and presentation preparation were carried out under the user’s December 7 authorization for later review. Every material change is documented rather than silently treated as final.')
d.add_heading('Recommended final sequence',2)
p('Review the current findings and scope; finalize text; confirm source and course constraints; rehearse from cue phrases; publish the repository and HTML; compile in Overleaf; record the talk; check every submission link. Account access is not needed for the remaining local review.')
d.add_heading('Limits on completion claims',2)
p('No public repository, GitHub Pages site, Overleaf project or recording has been created. A local rebuild is not a public fresh-clone test. No current player shopping list, causal league ranking, guaranteed profit or implemented recruitment optimization is claimed.')
page();h('Change history and sources',6)
table(['Date','Change'],[
('November 30 2026','Business objective drafted around financial returns and contribution. User made position by source league central. Broad club pool retained.'),('November 30 2026','Initial 1,547 paid-move prototype, seven figures, full-sample models, reports and workbook created. Profit and transfer-type limitations recorded.'),('December 7 2026','Matched historical transfer lists; found two flagged loans in the earlier matched prototype. Chose complete seasons and a corroborated non-loan sample.'),('December 7 2026','Refined sample: 1,282 signings. Added buyer prior strength, coverage checks, cluster intervals, selected exit analysis and complete model diagnostics.'),('December 7 2026','Removed unverified position and future-inferred destination context from predictive equations. Position remains central in descriptive comparisons.'),('December 7 2026','Rebuilt reports around current statements, created presentation and review aids, and refreshed this workbook as version 5.')])
d.add_heading('Source links',2)
link('Cariboo Transfermarkt datasets','https://github.com/dcaribou/transfermarkt-datasets')
link('d2ski Football transfers dataset','https://github.com/d2ski/football-transfers-data')
p('Supplemental commit: 88ffbc211f665e81da9b32f2f7353f3aed14258b. Primary database source commit and raw checksums are in the provenance record. The course source is BUAN 314–370 Project Instructions, University of San Diego, Dr. Levkoff.')
p('Current empirical evidence: output/review/summary.json, cohort_flow.csv, league_position_uncertainty.csv, scenarios.csv, model_coefficients.csv, sensitivity.csv and design_audit.json. Current decisions and codebook are in documentation. These locators make each calculation traceable in the project package.')
# No title borders inherited from the original template.
for el in list(d.styles.element.iter(qn('w:pBdr'))):el.getparent().remove(el)
d.save(target)
print('Updated workbook',target)
