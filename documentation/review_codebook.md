# Current codebook

| Variable | Definition | Missing rows |
|---|---|---:|
| observation_id | Sequential signing observation number, used for audit rather than prediction. | 0 |
| player_id | Source player key used privately for joins and repeated-player clustering; omit from public page. | 0 |
| transfer_date | Primary recorded signing date; period July 1 2015 through June 30 2021. | 0 |
| signing_season | Start year of signing season, with July 1 as the season boundary. | 0 |
| signing_year | Calendar year of signing; retained for audit, not in the revised model. | 0 |
| from_club_id | Source origin-club key, used privately for exact matching. | 0 |
| to_club_id | Source buying-club key, used privately for exact matching. | 0 |
| age | Days from source birth date to signing divided by 365.2425; birth date is not exported. | 0 |
| acquisition_fee_eur | Primary positive recorded acquisition fee in EUR; not total acquisition cost. | 0 |
| signing_value_eur | Primary estimated market valuation at signing, EUR; one missing retained. | 1 |
| future_value_eur | Latest valuation within 180 days before the third signing anniversary, EUR; not revenue. | 0 |
| followup_date | Third calendar anniversary of signing. | 0 |
| followup_valuation_date | Actual selected valuation date, no later than the follow-up date. | 0 |
| valuation_change_eur | Future valuation minus signing valuation, EUR; neither transfer fee surplus nor profit. | 1 |
| position_group | Consolidation of supplemental transfer-list field position; used descriptively only. | 0 |
| player_pos | Supplemental transfer-list role abbreviation; historical tactical correctness not independently verified. | 0 |
| source_league | Modal origin-club domestic competition during 365 days before signing; UNOBSERVED for missing match coverage. | 0 |
| destination_league | Supplemental signing-season destination league; only the five major domestic leagues retained. | 0 |
| prior_minutes | Recorded domestic league minutes during 365 days before signing; rows with missing coverage excluded. | 0 |
| prior_goals | Recorded domestic league goals during the 365-day prior window. | 0 |
| prior_assists | Recorded domestic league assists during the 365-day prior window. | 0 |
| prior_appearances | Number of recorded player appearance rows in the domestic league during the prior window. | 0 |
| post_minutes | Recorded minutes for the buying club in its domestic league during the first 365 days. | 0 |
| club_matches | Buying-club fixtures recorded in its selected domestic league during first 365 days. | 0 |
| first_year_minutes_share | post_minutes divided by (90 times club_matches); share of available minutes for one player, not total team player-minutes. | 0 |
| sporting_success | 1 if first_year_minutes_share is at least 0.50, otherwise 0. | 0 |
| buyer_prior_matches | Number of recorded buying-club domestic league games in 365 days strictly before signing. | 0 |
| buyer_prior_ppg | Buying-club points per covered prior match if at least 20 matches observed; otherwise missing. | 81 |
| buyer_prior_strength | High if prior PPG at least 1.75; Low if below 1.25; Middle otherwise; Unobserved if fewer than 20 prior games. | 0 |
| post_match_appearance_coverage | Fraction of observed buying-club league fixtures with at least 11 player appearance records; require at least 0.95. | 0 |
| fee_difference_eur | Primary acquisition fee minus supplemental fee; missing if supplemental fee absent. | 2 |
| resale_status | Classification of first recorded departure within three years, with unverified types and loans kept separate. | 0 |
| resale_fee_eur | Supplemental fee for corroborated permanent first departure; confirmed free departure counted as zero, unknown fee stays missing. | 1080 |
| observed_fee_surplus_eur | Known permanent first-departure fee minus primary acquisition fee; excludes all other costs and selected sample only. | 1080 |
| first_departure_date | First recorded departure date within follow-up window if any. | 529 |