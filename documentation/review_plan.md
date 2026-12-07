# December 7 review plan and rationale

Recorded when extending the existing analysis, before refitting revised equations. Earlier exploratory results were already visible; these are transparent expectations, not preregistration.

Fee: a higher recorded fee should be associated with higher future valuation; its sporting relationship may be weaker.
Age: older recruits may contribute sooner but have lower future valuation growth.
Prior minutes: established prior involvement may be associated with later contribution.
Source league: included as a known pre-signing market context; no direction assumed for every category.
Buying-club prior strength: higher competitive strength may make immediate minutes harder to obtain; observed PPG is an imperfect proxy and missing coverage is explicit.
Signing season: categorical market/cohort control; no universal direction assumed.

Position remains central to descriptive league-by-role comparisons. It is intentionally excluded from predictive equations because the transfer-list role's historical tactical validity has not been independently verified. No latest current-club or future match feature is a predictor. All retained processed rows are used in each model. No automatic selection, holdout split, probability capping or automatic outlier deletion.

Bootstrap: 400 resamples of unique players, preserving all moves for each sampled player, random seed 20261207. This measures empirical sampling variation, not systematic missing-data uncertainty. Display league-role cells with n>=20, and show counts and wide intervals.
