# Football recruitment value and scouting markets

Ahmed Zakzouk, BUAN 314–370. Consolidated review, December 15, 2026.

**Current analysis: 1,774 signings, 1,338 players.** Report, interactive page and workbook have been consolidated. Student review/personal postmortem, source-suitability resolution, Overleaf compilation, public repository/Pages and public fresh-copy checks remain pending. No claim that this is submitted or fully rubric-compliant.

## Open the deliverables
- [Current report PDF](report/current/main.pdf)
- [Offline interactive report](docs/index.html) — open locally; public Pages URL pending.
- [Project workbook](Football_Recruitment_Project_Workbook.docx)
- [Requirements progress](documentation/submission_readiness_20261215.md)
- [Personal postmortem](documentation/postmortem.md) — student work pending.
- [Current model summaries and checks](output/extended/)
- [Source register](documentation/source_register.md)
- [Slides PDF](presentation/AZakzouk_Football_Recruitment_Slides_Corrected.pdf)
- [Prompt log](documentation/prompt_log.md)
- [Fresh-copy replication check](documentation/replication_check.md)

The recorded presentation was waived by the December 9 announcement. The December 16 slides PDF summarizes the current results and is marked for review.

## Three problem statements

**Descriptive**: A football club's sporting director needs to understand how first-year playing contribution and estimated player-value development varied by acquisition fee, age, position and source league among 1,774 paid non-loan signings into Europe's five major leagues, with signing seasons 2015/16–2022/23 represented. Comparing the outcomes separately and how often signings achieved both substantial contribution and nonnegative valuation growth can inform recruitment spending and scouting priorities across different club contexts.

**Predictive**: At signing, estimate the player's market valuation approximately three years later in euros and the probability of supplying at least 50% of the buying club's available league minutes for one player during the next 365 days. Inputs are recorded acquisition fee, age, prior playing minutes, source league, prior buying-club strength and signing season, restricted to information available at signing.

**Prescriptive**: Given available candidates, which combination should the sporting director sign to maximize a club-specific weighted combination of expected playing contribution and estimated player-value development, subject to a recruitment budget and positional requirements? The weights reflect competitive and financial priorities; implementation needs comparable outcome scales, validated predictions, availability, asking prices, wages and contracts.

## Reproduce in five steps
1. Obtain this project folder. Install Python and a pdfLaTeX/BibTeX distribution (such as TeX Live or MiKTeX).
2. Create/activate a Python environment, then run `python -m pip install -r requirements.txt`.
3. Run `python scripts/run_submission.py` from the project root. It downloads/checks pinned raw sources, builds baseline and extension, refits both full-sample linear models, creates figures, reports and workbook, and checks consistency.
4. Open `report/current/main.pdf` and `docs/index.html`; inspect `output/extended/validation.json` and `consolidation_check.json`. The strict 0.20 correlation screen is a disclosed concern (sporting target–age = 0.194; course wording is approximate), not a hidden pass.
5. For the required Overleaf step, upload the separate source ZIP, compile main.tex, review the PDF, and synchronize any edits back to report/current/. Public deployment and fresh-copy verification happen after account setup.

The raw database is about 201 MiB. [The source register](documentation/source_register.md) documents which inputs support the original and extended signing cohorts. Download time depends on connection speed. A fresh local clone completed the master build in 98.8 seconds, including source downloads. Check the GitHub-hosted copy once published. Raw data are excluded from Git and the delivered ZIP. Hash mismatches stop execution. Academic-use/original collection and supplemental data reuse permissions remain unresolved; no public release is authorized by this README.

## Folder map and run order
- data/raw/: original checksum-verified source bytes (downloaded; excluded from archive/Git).
- data/processed/: working cohorts generated locally, with linkage keys kept outside Git.
- output/extended/: authoritative current tables, metrics, figures, page data and validation.
- report/current/: current LaTeX source, section files, bibliography and report figures.
- docs/index.html: single offline interactive file, with its own CSS/JavaScript and no remote assets.
- documentation/: provenance, decisions, codebook, wrangling, prompt record, evidence and readiness audit.
- presentation/: slide PDF for the current analysis.

| Scripts | Reads | Writes / purpose |
|---|---|---|
| 00–02 | Pinned database, original supplement | Source download/audit and historical prototype |
| 06–14 via run_all.py | Raw sources and historical cohort | Historical refined analysis, reports and coverage supplement |
| 15–16 | Pinned newer supplement, raw database, old cohort | Source feasibility/overlap audit and expanded cohort |
| 17–18 | Expanded cohort | Current figures, OLS/LPM, financial comparisons and numerical checks |
| 19 | Current tables and figures | LaTeX sections, bibliography, PDF and report content |
| 20 | Current page data/report content | Rebuilt offline HTML |
| 21 | Current summaries, decisions and template | Current workbook |
| 22 | PDF, HTML, codebook, saved browser checks | Consolidation checks |

`documentation/current_runtime.json` records versions. Figures/models use pandas, NumPy, statsmodels and Matplotlib; source joins use DuckDB; workbook uses python-docx; PDF checks use PyMuPDF. All stages are Python except pdfLaTeX/BibTeX. Optional browser QA uses Playwright; the saved desktop/mobile result is evidence of the local check, not a newly published-site test.

## AI use and process
OpenAI Codex implemented analysis, documentation, figures and draft prose. The user supplied football objectives, position/source-league emphasis and substantive review decisions. Decisions made after an initial draft are recorded as review decisions; retrospective rationale is not presented as prospective expectations. The personal reflection must use the student's own ratings/experience. Evidence and exact/retrospective prompt records are retained. There is no recording or sent submission email.
