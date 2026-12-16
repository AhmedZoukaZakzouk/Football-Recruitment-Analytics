# Current proposal and viability review

Descriptive: A football club's sporting director needs to understand how first-year playing contribution and estimated player-value development varied by acquisition fee, age, position and source league among 1,774 paid non-loan signings into Europe's five major leagues, with signing seasons 2015/16–2022/23 represented. Comparing the outcomes separately and how often signings achieved both substantial contribution and nonnegative valuation growth can inform recruitment spending and scouting priorities across different club contexts.

Predictive: At signing, estimate the player's market valuation approximately three years later in euros and the probability of supplying at least 50% of the buying club's available league minutes for one player during the next 365 days. Inputs are recorded acquisition fee, age, prior playing minutes, source league, prior buying-club strength and signing season, restricted to information available at signing.

Prescriptive: Given available candidates, which combination should the sporting director sign to maximize a club-specific weighted combination of expected playing contribution and estimated player-value development, subject to a recruitment budget and positional requirements? The weights reflect competitive and financial priorities; implementation needs comparable outcome scales, validated predictions, availability, asking prices, wages and contracts.

| Criterion | Status | Evidence / resolution |
|---|---|---|
| Access | Pass | Public snapshot and pinned CSVs downloaded/checksummed |
| License / academic use | Concern | Primary publisher CC0; original terms and supplemental reuse need resolution |
| Relevance | Pass for scoped measures | Contribution, estimated later value and acquisition fees; full profit intentionally not claimed |
| Granularity | Pass | Unique signing-level observations |
| Size | Pass | 1774 observations, 1338 players |
| Variable mix | Pass | Numeric and categorical inputs plus binary target |
| Correlation | Borderline review | Fee/value 0.641; age/contribution 0.194 versus course wording about 0.2 |
| Documentation | Pass with limitations | Publisher schemas and transformation code; transfer-list role qualified |
| Provenance | Concern | Exact files/commits/hashes documented; original collection terms still open |
| Privacy / identifiers | Concern | No names or birth dates in processed outputs; source IDs retained privately for linkage/clustering pending course/public export review |
| Prescriptive growth | Acceptable concern | Candidate availability, wages/contracts/full costs needed for implementation |

This scorecard is not falsely marked fully passed. Read submission_readiness_20261215.md for remaining work. Earlier proposals remain in local version history.
