# December 7 wrangling log

| Step | Rule | Before | After | Excluded |
|---|---|---:|---:|---:|
| 1 | Six complete signing seasons 2015/16 through 2020/21 | 7172 | 5820 | 1352 |
| 2 | Unambiguous player origin destination season corroboration | 5820 | 2316 | 3504 |
| 3 | Supplement identifies non-loan non-return non-retirement | 2316 | 2314 | 2 |
| 4 | Destination league from transfer-season listing is big five | 2314 | 2015 | 299 |
| 5 | Age 18 through 35 at signing | 2015 | 1994 | 21 |
| 6 | At least 25 observed destination matches and valid playing share | 1994 | 1967 | 27 |
| 7 | Prior domestic league appearance recorded; do not impute missing coverage | 1967 | 1293 | 674 |
| 8 | Three-year valuation within 180 days before anniversary | 1293 | 1288 | 5 |
| 9 | At least 95% of observed club fixtures have 11 or more player appearance records | 1288 | 1282 | 6 |

Raw files untouched. Supplemental rows normalized by transfer direction; ambiguous incoming keys excluded from matching. Exact m:1 match checked. Supplemental destinations replace post-match inferred destination as the sample league. Source-listed roles consolidated by explicit mapping. Models exclude role and future context; prior buyer strength uses only pre-signing matches. Missing buyer PPG becomes category Unobserved, not an invented numeric value. One missing signing valuation remains in model rows and is excluded only from summaries requiring valuation change. See current codebook for every derived field.
