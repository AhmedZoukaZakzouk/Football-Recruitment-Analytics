# Raw data audit

| Table | Rows | Columns |
|---|---:|---:|
| appearances | 1,894,350 | 13 |
| club_games | 177,916 | 11 |
| clubs | 796 | 17 |
| competitions | 65 | 11 |
| countries | 124 | 8 |
| game_events | 1,274,469 | 11 |
| game_lineups | 3,179,016 | 10 |
| games | 88,958 | 23 |
| national_teams | 124 | 17 |
| player_valuations | 656,301 | 6 |
| players | 50,149 | 26 |
| transfers | 175,165 | 10 |

## Transfer fee limitations
{
  "transfer_composite_duplicates": 0,
  "transfer_player_date_duplicates": 118,
  "fees": {
    "all": 175165,
    "unknown": 61526,
    "zero": 96085,
    "positive": 17554,
    "future_dated": 520
  },
  "snapshot_commit": "e44f186d6f06dd8452aaf54c7921ba66c961f637"
}

Publisher schema says zero means a free transfer, but its transformation code also maps all unrecognized fee strings to zero. Transfer type is absent. Loan-related entries cannot be identified reliably from the curated table. Exact realized signing profitability is therefore not established.

Complete field missingness and date ranges: output/tables/raw_audit.json. No raw rows modified.