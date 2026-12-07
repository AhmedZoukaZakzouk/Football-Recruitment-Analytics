# Current interactive report plan

Every current report figure is rebuilt in inline JavaScript or CSS from script-supplied page data. No static chart images, remote fonts or chart libraries.

| Figure | Purpose | Interaction |
|---|---|---|
| 01_fee_distribution | Most signings cost less than the highest-fee outliers | Static reconstruction |
| 02_fee_value | Fee and later valuation correlate at 0.64 | Position filter on scatter |
| 03_role_minutes | Playing contribution varies within every role | Static reconstruction |
| 04_role_success | Role differences come with substantial uncertainty | Sort roles by rate or name |
| 05_league_role | Only well-populated league-role cells are displayed | Change minimum cell size and show confidence intervals |
| 06_correlation | The targets relate differently to price and age | Static reconstruction |
| 07_age_tradeoff | Age reveals a sporting and valuation trade-off | Static reconstruction |
| 08_model_fit | The valuation model leaves sizable individual errors | Static reconstruction |
| 09_residuals | Large errors remain across the fitted-value range | Static reconstruction |
| 10_lpm_probabilities | The sporting model does not cleanly separate outcomes | Static reconstruction |
| 11_coverage | Prior appearance coverage varies across source markets | Static reconstruction |
| 12_observed_surplus | Observed sale surplus covers a selective minority | Static reconstruction |

Explorer: position, source league, age range and maximum fee update the historical scatter and count, success rate and median valuation change. Starting controls: all roles, all origins, all ages, EUR20m cap. Empty selection gives a message. Model scenarios remain explicitly historical hypothetical cases.
