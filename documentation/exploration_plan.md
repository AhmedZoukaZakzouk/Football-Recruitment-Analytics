# Exploration plan
Recorded before generating group charts, after inspecting overall correlations. Expectations below are analyst hypotheses, not historical preregistration.

| Question | Expected pattern | What found | Evidence |
|---|---|---|---|
| Fee and future value | Higher fees associated with higher later values | Correlation 0.633; not causal | correlations.csv, figure 02 |
| Position and minutes | Roles differ in opportunity and selection | Distribution and success rates vary; do not equate with player quality | position_summary.csv, figures 03–04 |
| Source league by position | Origin comparisons vary by role | Many cells too small; display only n>=20; no league advantage established | league_position_summary.csv, figure 05 |
| Cohort variation | Market and recruitment conditions vary by period | Year-to-year variation visible; partial boundary years matter | year_summary.csv, figure 07 |
| Linear models | Some association, limited sporting prediction | OLS R² 0.482; LPM accuracy 63.5% in sample, baseline 50.7% | model summaries |

Alternative explanations include buying-club quality, competition for places, injuries, tactical fit, loan type, price selection and incomplete coverage. None of the group differences is a causal effect.
