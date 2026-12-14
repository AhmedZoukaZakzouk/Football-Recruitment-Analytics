# Recency review — December 14, 2026

User selected option A: investigate extension using newer verified transfer-type records. This is an actual post-draft revision, not an original scope decision.

## Finding
The eordo/transfermarkt-data repository has five-major-league CSVs with Transfermarkt player IDs, transfer direction, named buyer/seller, EUR fees, transfer-list roles and loan flags. Its published parser classifies loan fees, loan transfers and loan ends as loans. Incoming records were matched on player ID, signing season and normalized full buyer/seller names. No fuzzy or fee-only join was used. Thirty ambiguous incoming rows across the screened files were excluded. Normalization only removes accents, punctuation and case; numeric club IDs were coerced before mapping names.

The original main raw snapshot has valuations through June 12, 2026, appearances through June 28 and games through July 6. Scheduled future transfers through 2030 are not evidence of observed follow-up. For a fully elapsed three-year anniversary, the latest eligible signing date in this snapshot is June 12, 2023. A blanket claim of full follow-up through June 30, 2023 would be inaccurate. This is a snapshot cutoff, not a claim about the latest data available anywhere.

| Signing season | Exact type matches | Non-loan matches | Pass age, prior records, valuation, elapsed follow-up and post-appearance checks |
|---|---:|---:|---:|
| 2020/21 | 233 | 233 | 172 |
| 2021/22 | 288 | 288 | 211 |
| 2022/23 | 405 | 405 | 281 |

The 2020/21 rows are an overlap check, not additions to the earlier sample. The two newer seasons supply 492 candidate additions. Production sample/model estimates have not been changed. Exact-name joins can miss legitimate transfers when club labels differ; matchability remains an additional selection condition. Fees differ across snapshots for some matches; positive primary fees were retained for comparability in this audit. Public-reuse permissions for original collection and the candidate data remain unresolved; the scraper repository MIT license does not establish a data license.

## Next implementation stage
Preserve the December 7 cohort as a historical checkpoint. Merge qualified 2021/22 and 2022/23 candidates into a new version, audit source-dependent coverage and discontinuities, regenerate buyer prior strength, predictions, uncertainty summaries and user-approved comparisons, then reconcile every report. Old sample counts, fee-band counts and model findings are provisional until that rebuild. New eligibility choices still need the user's substantive review. The audit script is standalone and does not alter the production outputs.

## Sources
- https://github.com/eordo/transfermarkt-data — publisher documentation and data schema.
- https://github.com/eordo/transfermarkt-scraper/blob/master/scraper.py — inspected fee/loan parsing, not executed against Transfermarkt.
- source_manifest.json — immutable commit URLs, retrieval date and SHA256 of every downloaded CSV. Raw CSVs are excluded from the checkpoint.
