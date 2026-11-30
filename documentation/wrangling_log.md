# Wrangling log

Provisional design choices made under the user’s authorization to proceed autonomously. These do not establish a final viability pass.

| Step | Rule | Rows before | Rows after | Script |
|---|---|---:|---:|---|
| 0 | Positive fee moves with player match and different clubs | 175165 | 7172 | 02_build_provisional.py |
| 1 | Destination observed as a big five league | 7172 | 2473 | 02_build_provisional.py |
| 2 | Age 18 to 35 at transfer | 2473 | 2446 | 02_build_provisional.py |
| 3 | Position known and at least 25 destination league matches observed | 2446 | 2350 | 02_build_provisional.py |
| 4 | At least one prior domestic league appearance recorded | 2350 | 1553 | 02_build_provisional.py |
| 5 | Three-year valuation observed within prior 180 days | 1553 | 1547 | 02_build_provisional.py |
| 6 | Valid league minute share | 1547 | 1547 | 02_build_provisional.py |

Derived variables: age from birth date; signing_year; follow-up three years after transfer; first_year_minutes_share = buying-club league minutes over first 365 days / (90 times observed buying-club games in its modal domestic league); sporting_success = share >= 0.50. This threshold is a practical draft and requires sensitivity checks. Signing price is observed fee, not necessarily permanent acquisition cost. Null prior appearance totals are excluded, not changed to zero. Zero post minutes are used only when destination games are observed; incomplete player coverage can still create false zeros.

Source league is modal origin-club domestic competition during the prior 365 days, based on matches; UNOBSERVED means missing coverage, not a league. Destination league is modal buying-club domestic competition in the following 365 days; it is used for sample definition and known destination context, not as a strictly historical predictor. Position is the latest profile field, not verified historical position. No missing outcomes imputed.
