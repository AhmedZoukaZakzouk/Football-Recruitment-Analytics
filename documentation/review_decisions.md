# December 7 design decisions

{
  "date": "2026-12-07",
  "supplement_url": "https://raw.githubusercontent.com/d2ski/football-transfers-data/88ffbc211f665e81da9b32f2f7353f3aed14258b/dataset/transfers.csv",
  "supplement_sha256": "d55e546baf3777150b2f3ad6fe18ca984d51ce08705e6bd93c160df752f78922",
  "supplement_rows": 70006,
  "supplement_license": "No explicit license found in repository listing; unresolved for redistribution",
  "matching_audit": {
    "original_rows": 1547,
    "matched": 1499,
    "matched_nonloan": 1497,
    "matched_loan": 2,
    "unmatched": 48,
    "ambiguous_supplement_keys_excluded_rows": 298
  },
  "n": 1282,
  "unique_players": 1009,
  "prior_coverage_eligible": 1967,
  "prior_coverage_missing": 674,
  "source_unobserved": 81,
  "fee_disagreement_count": 100,
  "post_coverage_min": 0.9736842105263158,
  "resale_status": {
    "No recorded departure within three years": 529,
    "First departure loan or loan return": 324,
    "First departure type not corroborated": 220,
    "Corroborated permanent first departure with known fee": 202,
    "Permanent departure fee unknown": 7
  },
  "financial_decision": "Primary numeric target remains three-year market valuation. Actual fee surplus is a selective supplementary description only, not profit or an unconditional return model."
}

Known recorded positive fees are used, not zero-coded values. Raw source files remain unchanged. Supplemental matching is exact on player, origin club, destination club and season; ambiguous supplemental keys excluded. Complete six-season window avoids presenting the partial 2021/22 supplemental release as full coverage. Position comes from transfer-list role, but its historical tactical accuracy is not independently verified. No position term is used in prediction because strict recruitment-time validity is uncertain. The destination league is observed in the transfer-season listing, not inferred as a predictor from future matches. Buying-club strength uses pre-arrival results only. Primary fees are retained when sources disagree and the disagreement is counted. No currency mixing. Resale analysis assesses first departure only; loans and uncorroborated types are not counted as sales. Missing exit fees are not zero. Transfer fee surplus excludes wages, agent fees, loan income, clauses and acquisition amortization; it is not total profit.
