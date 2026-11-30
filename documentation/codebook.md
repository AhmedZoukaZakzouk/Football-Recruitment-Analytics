# Processed codebook

Source definitions: archived cur_transfers.py and publisher schemas. Derived definitions below are analyst choices, not publisher definitions. Birth dates are used only in the read-only join; names and birth dates are not exported.

| Variable | Origin | Definition | Missing rows |
|---|---|---|---:|
| player_id | Source key | Public player linkage identifier; never a model predictor | 0 |
| transfer_date | Source | Recorded date of move | 0 |
| from_club_id | Source key | Origin club linkage ID | 0 |
| to_club_id | Source key | Destination club linkage ID | 0 |
| acquisition_fee_eur | Source renamed | Recorded positive transfer fee in EUR; may include fee-bearing loan; not total cost | 0 |
| signing_value_eur | Source renamed | Estimated market value at transfer, EUR; one missing retained | 1 |
| age | Derived | Days from birth date to move / 365.2425 | 0 |
| position | Source renamed | Latest profile sub_position; historical role not verified | 0 |
| signing_year | Derived | Calendar year of move | 0 |
| followup_date | Derived | Third calendar anniversary of move | 0 |
| destination_league | Derived | Modal domestic competition of destination club over next 365 days | 0 |
| source_league | Derived | Modal domestic competition of origin club over prior 365 days; UNOBSERVED for no match coverage | 0 |
| followup_valuation_date | Selected source | Latest valuation date <= anniversary and >= anniversary minus 180 days | 0 |
| future_value_eur | Selected source | Estimated valuation in EUR on followup_valuation_date; not profit | 0 |
| prior_minutes | Aggregated | Recorded domestic league minutes in prior 365 days | 0 |
| prior_goals | Aggregated | Recorded domestic league goals in prior 365 days | 0 |
| prior_assists | Aggregated | Recorded domestic league assists in prior 365 days | 0 |
| prior_appearances | Aggregated | Count of recorded prior domestic league appearance rows | 0 |
| post_minutes | Aggregated | Recorded domestic league minutes for buying club in next 365 days | 0 |
| club_matches | Aggregated | Observed buying club matches in modal destination league over next 365 days | 0 |
| first_year_minutes_share | Derived | post_minutes / (90 * club_matches) | 0 |
| sporting_success | Derived binary | 1 if first_year_minutes_share >=0.50 else 0 | 0 |
| valuation_change_eur | Derived | future_value_eur minus signing_value_eur; estimated change not cash return | 1 |
| position_group | Derived categorical | Scripted consolidation of latest sub_position | 0 |