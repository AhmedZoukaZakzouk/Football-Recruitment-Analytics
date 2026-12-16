# User decision review — December 14, 2026

These are decisions made during review of an existing analysis draft. They are not claimed as decisions made before the original analysis.

| Decision | User-approved choice | Implementation status |
|---|---|---|
| Business framing | Recruitment value + source league by position scouting | Agreed; report wording integration pending |
| Audience | Sporting directors across club contexts and spending levels | Agreed; fee is not club wealth |
| Descriptive | Separate contribution and valuation outcomes, plus joint outcome | Existing analysis; wording integration pending |
| Predictive | Later valuation and first-year substantial contribution; full-sample OLS/LPM | Existing models retained |
| Prescriptive | Club-specific weighted outcomes under budget and positional constraints | Proposal only; no new score claimed |
| Financial comparisons | Both growth relative to signing valuation and later valuation relative to acquisition fee | Approved; full report integration pending; neither is profit |
| League-position sample display | All observed cells, with counts and uncertainty/small-sample warnings | Approved; older report currently displays minimum 20; revision pending |
| Spending | D bands, quartiles, exact fees | Band counts verified; draft report integration pending |
| D boundaries EURm | [0,5), [5,10), [10,15), [15,25), [25,40), [40,60), [60,infinity) | Current paid-fee sample minimum EUR0.1m; seven counts 383,288,167,229,127,50,38 |
| Missing prior records | Option B: preserve core sample/models; supplementary comparisons of excluded signings | Completed by script 14; report integration pending |
| Recording | Professor waived recording requirement in supplied December 9 announcement | Old recording requirements must be removed during document revision |

## Review implications
The supplementary selection audit compares prior-available and prior-missing groups at the 1967-row stage. It does not claim to correct missingness or turn unknown prior minutes into zero. Outcome denominators differ and are given in selection_review.json. Broad scouting recommendations must acknowledge different coverage across markets and younger/lower-fee recruitment profiles.

The original main models still contain all 1282 rows of their processed cohort. No models were silently refitted or predictors changed in this review. Expected patterns were not recorded prospectively by the user; any retrospective rationale must remain labeled as such.

## Remaining review
Source terms and public linkage identifiers; other eligibility rules; user predictor reasoning; guided numeric verification; user-written findings and final reflection; consolidate all approved changes in report, HTML, slides and workbook; compile final Overleaf; publish and test final repository/Pages. No public publication or email has occurred.

## Recency decision
User questioned the 2021 cutoff and chose A (investigate newer transfer-type records to extend the main sample). Audit supports 492 candidate additions in 2021/22–2022/23 with latest fully elapsed signing date June 12, 2023 under the existing valuation snapshot. Production models/reports remain unchanged pending versioned integration. Detailed counts and caveats are in documentation/recency_review.

## Implemented extension
User said "yes, next" after the recency feasibility audit. Versioned integration now adds 492 signings, giving 1774 observations/1338 players. Both models refitted on all rows with the existing draft specification; source overlap and common-source checks saved. All observed league-position cells, D fee bands/quartiles and both financial comparisons generated. The main source/method decisions are approved as recorded; predictor reasoning and final conclusions still require user review. A strict numeric-correlation screen now fails at 0.194 versus 0.20; assignment wording is approximate and no result was altered to force a pass. Formal report/HTML/slides/workbook integration remains pending.

## December 15 consolidation
User approved switching to finishing for submission tomorrow night with 2–3 hours of personal time; no GitHub/Overleaf accounts yet. Scope frozen at the expanded 1774-signing analysis; optional latest-season section deferred. Report/current, offline HTML and workbook now consolidated; 14 main report pages, verified bibliography and full numeric matrix appendix. Local master rebuild completed in 69.7 seconds with cached raw files. The public fresh-copy and actual Overleaf steps remain pending. Source and correlation concerns are still disclosed. Presentation/recording omitted from this readiness view as requested; recording waiver is explicit, earlier slides retained separately.
