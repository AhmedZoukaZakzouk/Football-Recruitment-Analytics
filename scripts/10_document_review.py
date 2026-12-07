from pathlib import Path
import json,platform,sys
import pandas as pd
R=Path(__file__).resolve().parents[1];O=R/'output/review';d=pd.read_csv(R/'data/processed/review_recruitment.csv');S=json.loads((O/'summary.json').read_text());A=json.loads((O/'design_audit.json').read_text())
defs={
'observation_id':'Sequential signing observation number, used for audit rather than prediction.',
'player_id':'Source player key used privately for joins and repeated-player clustering; omit from public page.',
 'transfer_date':'Primary recorded signing date; period July 1 2015 through June 30 2021.',
'signing_season':'Start year of signing season, with July 1 as the season boundary.',
'signing_year':'Calendar year of signing; retained for audit, not in the revised model.',
'from_club_id':'Source origin-club key, used privately for exact matching.',
 'to_club_id':'Source buying-club key, used privately for exact matching.',
'age':'Days from source birth date to signing divided by 365.2425; birth date is not exported.',
'acquisition_fee_eur':'Primary positive recorded acquisition fee in EUR; not total acquisition cost.',
'signing_value_eur':'Primary estimated market valuation at signing, EUR; one missing retained.',
'future_value_eur':'Latest valuation within 180 days before the third signing anniversary, EUR; not revenue.',
'followup_date':'Third calendar anniversary of signing.',
'followup_valuation_date':'Actual selected valuation date, no later than the follow-up date.',
'valuation_change_eur':'Future valuation minus signing valuation, EUR; neither transfer fee surplus nor profit.',
'position_group':'Consolidation of supplemental transfer-list field position; used descriptively only.',
'player_pos':'Supplemental transfer-list role abbreviation; historical tactical correctness not independently verified.',
'source_league':'Modal origin-club domestic competition during 365 days before signing; UNOBSERVED for missing match coverage.',
'destination_league':'Supplemental signing-season destination league; only the five major domestic leagues retained.',
'prior_minutes':'Recorded domestic league minutes during 365 days before signing; rows with missing coverage excluded.',
'prior_goals':'Recorded domestic league goals during the 365-day prior window.',
'prior_assists':'Recorded domestic league assists during the 365-day prior window.',
'prior_appearances':'Number of recorded player appearance rows in the domestic league during the prior window.',
'post_minutes':'Recorded minutes for the buying club in its domestic league during the first 365 days.',
'club_matches':'Buying-club fixtures recorded in its selected domestic league during first 365 days.',
'first_year_minutes_share':'post_minutes divided by (90 times club_matches); share of available minutes for one player, not total team player-minutes.',
'sporting_success':'1 if first_year_minutes_share is at least 0.50, otherwise 0.',
'buyer_prior_matches':'Number of recorded buying-club domestic league games in 365 days strictly before signing.',
'buyer_prior_ppg':'Buying-club points per covered prior match if at least 20 matches observed; otherwise missing.',
'buyer_prior_strength':'High if prior PPG at least 1.75; Low if below 1.25; Middle otherwise; Unobserved if fewer than 20 prior games.',
'post_match_appearance_coverage':'Fraction of observed buying-club league fixtures with at least 11 player appearance records; require at least 0.95.',
'fee_difference_eur':'Primary acquisition fee minus supplemental fee; missing if supplemental fee absent.',
'resale_status':'Classification of first recorded departure within three years, with unverified types and loans kept separate.',
'resale_fee_eur':'Supplemental fee for corroborated permanent first departure; confirmed free departure counted as zero, unknown fee stays missing.',
'observed_fee_surplus_eur':'Known permanent first-departure fee minus primary acquisition fee; excludes all other costs and selected sample only.',
'first_departure_date':'First recorded departure date within follow-up window if any.'}
assert set(d.columns)==set(defs)
book=[{'variable':col,'definition':defs[col],'type':str(d[col].dtype),'missing':int(d[col].isna().sum())} for col in d.columns]
(R/'documentation/review_codebook.json').write_text(json.dumps(book,indent=2))
(R/'documentation/review_codebook.md').write_text('# Current codebook\n\n| Variable | Definition | Missing rows |\n|---|---|---:|\n'+'\n'.join(f'| {r["variable"]} | {r["definition"]} | {r["missing"]} |' for r in book))
(R/'documentation/review_plan.md').write_text('''# December 7 review plan and rationale

Recorded when extending the existing analysis, before refitting revised equations. Earlier exploratory results were already visible; these are transparent expectations, not preregistration.

Fee: a higher recorded fee should be associated with higher future valuation; its sporting relationship may be weaker.
Age: older recruits may contribute sooner but have lower future valuation growth.
Prior minutes: established prior involvement may be associated with later contribution.
Source league: included as a known pre-signing market context; no direction assumed for every category.
Buying-club prior strength: higher competitive strength may make immediate minutes harder to obtain; observed PPG is an imperfect proxy and missing coverage is explicit.
Signing season: categorical market/cohort control; no universal direction assumed.

Position remains central to descriptive league-by-role comparisons. It is intentionally excluded from predictive equations because the transfer-list role's historical tactical validity has not been independently verified. No latest current-club or future match feature is a predictor. All retained processed rows are used in each model. No automatic selection, holdout split, probability capping or automatic outlier deletion.

Bootstrap: 400 resamples of unique players, preserving all moves for each sampled player, random seed 20261207. This measures empirical sampling variation, not systematic missing-data uncertainty. Display league-role cells with n>=20, and show counts and wide intervals.
''')
(R/'documentation/financial_measure_decision.md').write_text(f'''# Financial measure decision

Primary financial outcome: estimated market valuation three years after signing. Descriptive value growth is follow-up valuation minus the signing valuation. Neither is realized revenue, return on investment or club accounting profit.

Supplementary outcome: observed transfer fee surplus for {S['resale']['n']} corroborated permanent first departures with known fees. It is first-departure fee minus primary acquisition fee. The median is EUR{S['resale']['median_surplus_m']:.1f} million; {S['resale']['positive_count']} of {S['resale']['n']} are positive. This is a selected minority, not the probability that any recruit will produce a surplus. No-record, loan, uncorroborated type and unknown-fee cases remain separate. Later convenient sales are not substituted for an ambiguous first exit.

Why not use fee surplus as the main numeric target? Exit observations depend on selling, the supplemental observation period and fee disclosure. Restricting to those exits changes the population and could select successes. Fewer than 500 confirmed cases also fall below the course's usual sample gate. Unknown exits cannot be assigned zero return, and a still-owned player is not a financial failure.

Decision: retain the broader sporting-and-financial-value business question with explicit proxy language. Use the selected exit analysis to explain why accounting returns require more data, rather than make unsupported profit claims. This decision is available for user review and does not discard the original business motivation.
''')
(R/'documentation/source_register.md').write_text(f'''# Source register

1. David Cariboo, transfermarkt-datasets, https://github.com/dcaribou/transfermarkt-datasets. Source football records from Transfermarkt. Original downloaded database source commit e44f186d6f06dd8452aaf54c7921ba66c961f637. Original raw audit records checksum and coverage. Read-only source file reused, not redownloaded or overwritten.
2. d2ski, Football transfers dataset, https://github.com/d2ski/football-transfers-data. Retrieved December 7 2026 from published CSV. Commit 88ffbc211f665e81da9b32f2f7353f3aed14258b; SHA256 {A['supplement_sha256']}; {A['supplement_rows']:,} rows. Definitions from publisher README: IDs, transfer direction, fee in EUR, field position, loan and loan-end flags. Observed latest commit November 26 2021; use complete seasons through 2020/21. No explicit redistribution license found in repository listing.
3. Ewen Henderson, ewenme/transfers, https://github.com/ewenme/transfers. Screened as alternative. Retains raw fee descriptions but common documented columns lack player IDs, so exact ID matching would be weaker than the chosen supplement. Not merged.
4. eordo/transfermarkt-data, https://github.com/eordo/transfermarkt-data. Screened as alternative; not used in current calculations.

Both used datasets ultimately derive from Transfermarkt. Cross-publisher agreement corroborates parsing and linkage, not independent confirmation of the underlying transfer fee. Original collection terms and supplementary reuse permissions remain open before public dissemination. No claim that publicly downloadable means unrestricted redistribution.
''')
(R/'documentation/review_wrangling_log.md').write_text('# December 7 wrangling log\n\n'+'| Step | Rule | Before | After | Excluded |\n|---|---|---:|---:|---:|\n'+'\n'.join('| '+' | '.join(str(x) for x in row)+' |' for row in pd.read_csv(O/'cohort_flow.csv').itertuples(index=False,name=None))+'\n\nRaw files untouched. Supplemental rows normalized by transfer direction; ambiguous incoming keys excluded from matching. Exact m:1 match checked. Supplemental destinations replace post-match inferred destination as the sample league. Source-listed roles consolidated by explicit mapping. Models exclude role and future context; prior buyer strength uses only pre-signing matches. Missing buyer PPG becomes category Unobserved, not an invented numeric value. One missing signing valuation remains in model rows and is excluded only from summaries requiring valuation change. See current codebook for every derived field.\n')
# Complete interactive plan for all figures, including prototype reasons.
(R/'documentation/interactive_plan.md').write_text('# Current interactive report plan\n\nEvery current report figure is rebuilt in inline JavaScript or CSS from script-supplied page data. No static chart images, remote fonts or chart libraries.\n\n| Figure | Purpose | Interaction |\n|---|---|---|\n'+ '\n'.join(f'| {f["id"]} | {f["title"]} | '+('Position filter on scatter' if f['id']=='02_fee_value' else 'Sort roles by rate or name' if f['id']=='04_role_success' else 'Change minimum cell size and show confidence intervals' if f['id']=='05_league_role' else 'Static reconstruction')+' |' for f in S['figures'])+'\n\nExplorer: position, source league, age range and maximum fee update the historical scatter and count, success rate and median valuation change. Starting controls: all roles, all origins, all ages, EUR20m cap. Empty selection gives a message. Model scenarios remain explicitly historical hypothetical cases.\n')
# Append current exact prompt and honest correction record.
with (R/'documentation/prompt_log.md').open('a') as f:f.write('' if '## December 7 2026 autonomous review' in (R/'documentation/prompt_log.md').read_text() else '''\n## December 7 2026 autonomous review\nUser prompt: "go ahead, I will review anyway". Existing authorization: carry out remaining analysis and drafting with routine decisions documented for later review.\nActions: source screening; exact supplemental matching; complete-season restriction; non-loan confirmation; prior and post appearance coverage audit; conditional exit classification; revised model plan using only pre-signing data; player-cluster bootstrap; model diagnostic and scenario completion; reports, workbook and presentation drafts.\nUser-supplied direction retained: sporting and financial business framing, position by source league central, broad club pool and low-friction work.\nCorrections recorded: removed future-inferred destination and unverified role from predictors; stopped interpreting valuation as profit; retained negative linear valuations and out-of-range probabilities; no automatic outlier deletion. Supplement match initially had text/numeric club IDs and was repaired with explicit numeric coercion and ambiguous-key exclusion.\nEarlier record did not document true contemporaneous expectations; current rationale is labeled retrospective. No completed student reflection or recording is invented.\n''')
post=(R/'documentation/postmortem_evidence.md').read_text();post+=('' if 'December 7 evidence:' in post else '\nDecember 7 evidence: user’s position insight materially changed the analysis; source screening found 2 loan cases in earlier matched draft; 100 retained fees disagree across sources; prediction-time review removed unsafe contextual features; real models generate 65 negative valuation predictions and 8 out-of-range probabilities, disclosed rather than suppressed.\n');(R/'documentation/postmortem_evidence.md').write_text(post)
# Honest editable reflection aid, not purported personal experience.
(R/'documentation/postmortem_review_worksheet.md').write_text('''# Collaboration reflection review worksheet

Use actual prompt-log evidence to complete the final reflection. Example observations to assess, rather than claims about how the student personally felt:
- Strong coding support: pipeline, exact-key validations and report data embedding.
- Supervision needed: initial missing position comparison, delayed source checking, profit-versus-value scope correction and prediction timing.
- Error nearly missed: deployment-time context initially inferred from future matches; revised model removes it.
- Prompt evolution: early broad framing versus later requests for exact counts, source matches and reproducibility.

Rate these fifteen tasks using the assignment’s three categories and cite an actual log moment: brainstorming; statements; data search; viability; collection/provenance; preparation; codebook; exploration; figures; interactive report; models; version control; replication; static report; presentation.

The six final answers should cover strongest support, weakest support and cost, caught and nearly missed mistakes, prompt evolution, independent capability, and advice to a future student. Do not invent experiences or a completed rehearsal. Target about 500–800 words after review.
''')
print('Current documentation and codebook generated')
