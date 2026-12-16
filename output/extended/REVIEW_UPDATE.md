# Expanded analysis review — December 14, 2026

This version implements the user's approved extension beyond the old 2020/21 cutoff. It adds 492 signings to the historical 1282-row cohort. No old rows or outcomes were replaced. Existing numeric and LPM specifications were refitted on every row of the expanded processed sample; the user has not yet completed substantive predictor review. No holdout or automated predictor selection was introduced. Clustered inference and resampling account for repeated players.

## Current status
- Current analytical dataset: data/processed/extended_recruitment.csv.
- Current model outputs and prototype figures: output/extended/.
- Historical analytical checkpoint: data/processed/review_recruitment.csv and output/review/.
- As of December 15, report/current/, docs/index.html and the workbook are consolidated review outputs, including a full numeric correlation appendix. Overleaf compilation, student review and public checks remain pending. Earlier slides remain a historical draft.

## Comparison
| Measure | Historical sample | Expanded sample |
|---|---:|---:|
| Signings | 1282 | 1774 |
| Unique players | 1009 | 1338 |
| Substantial first-year contribution | 50.6% | 49.8% |
| Median valuation growth EURm | 0.30 | 0.00 |
| Joint success | 30.3% | 28.2% |
| Valuation R-squared | 0.490 | 0.487 |
| Valuation RMSE EURm | 13.41 | 13.59 |
| Sporting classification accuracy | 65.3% | 64.3% |
| Majority baseline accuracy | 50.6% | 50.2% |

Joint success uses 1773 rather than 1774 observations because one signing valuation is missing. The model targets remain complete. All model fit measures are in-sample descriptions, not future performance.

## Findings to review with the user
The direction of the age comparison persists: ages 18–21 show median valuation growth EUR4m and 32.9% substantial playing contribution; ages 30–35 show median growth EUR-4.1m and 72.2% contribution. The common-source subset also shows the broad young/old contrast, but it has different seasons and composition and is not an independent replication.

The whole-sample median valuation growth is now zero rather than EUR0.3m. This is not a measure of profit. The fee-band tables separately report later valuation minus purchase fee, preserving the user's two financial comparisons.

All 106 observed league-position cells are retained, including unobserved origin. Eighty-four have fewer than 30 signings and 32 have fewer than 5. Twenty-three cells have a single player or all-identical outcomes, so the resampling interval is not informative about uncertainty. Bootstrap intervals that collapse to a point must not be presented as certainty. Separate n>=20 and n>=30 views are saved as sensitivity checks, not substitutes for the complete table. Cells never observed are distinct from zero success.

## Source and selection limitations
The original 2020/21 cohort has 202 signings, of which 171 are corroborated by the newer exact-name source match. There are 172 eligible matches under the new rule, including one absent from the original cohort. The main extension preserves all original rows and adds only later seasons; the 663-row common-source diagnostic uses the overlap of 171 plus the 492 additions. Source and season cannot be separated cleanly, so changes cannot automatically be attributed to market conditions.

The latest fully elapsed signing cutoff supported by the valuation snapshot is June 12, 2023. The actual latest retained signing is January 31, 2023. We include 2022/23 signing-season observations, not a claim of complete coverage of every transfer through June 2023. Future-dated transfers do not establish observed follow-up.

The new-seasons missing-prior-record comparison contains 142 missing-record and 520 available-record signings before final valuation filtering. They show 24.6% versus 46.7% sporting contribution and median valuation growth EUR1m versus EUR-1.5m (separate observed denominators in the CSV). These figures describe the pre-filter groups, not the final sample. They reinforce the selection concern but do not correct it.

The known-fee first-exit supplement stays limited to the original cohort. No added signing is assigned zero resale profit or no departure merely because its exit has not been corroborated. Source academic-use/redistribution terms and course treatment of linkage IDs remain unresolved before publication.

## Requirement flag retained
The original strict >=0.20 numeric predictor-correlation check failed for sporting success after extension. Age correlates at 0.194387 and prior minutes at 0.189960. The assignment says about 0.2. This is a borderline requirement interpretation, not a broken calculation; it is explicitly pending user review. Future valuation correlates above 0.2 but cannot be used as a recruitment-time predictor. No rows or predictors were changed to manufacture a threshold pass. See validation.json for the retained false check and other independent checks.

## Rebuild
Run the original Python pipeline if needed, then python scripts/run_extended.py. Source CSVs are downloaded at an immutable commit and verified against stored hashes. Raw files are excluded from the project ZIP. Use scripts/run_submission.py for the consolidated report/HTML/workbook build. The analytical extension alone does not rebuild them. Earlier slides remain historical.
