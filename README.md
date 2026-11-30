# Football recruitment and financial value

## Status
Provisional analysis, not submission-ready. 1,547 paid moves and 1,188 unique players. This does not establish realized revenue or profit. Transfer-type, appearance coverage, source terms and identifiers remain open concerns.

## Review first
- Interactive report: [docs/index.html](docs/index.html), one offline file
- Static draft: [report/static/main.pdf](report/static/main.pdf)
- Workbook: [Football_Recruitment_Project_Workbook.docx](Football_Recruitment_Project_Workbook.docx)
- [Viability scorecard and statements](documentation/proposal.md)
- [Raw audit](documentation/data_audit.md)
- [Model results and tables](output/tables/)
- [Limitations and validation](output/tables/validation.json)

Public repository URL, GitHub Pages address and presentation recording: pending. Nothing has been published.

## Reproduce
Use Python 3.12 and install the pinned requirements in a project environment. Raw database is excluded from this package and from Git. Download it using `python scripts/00_download.py`; it is about 201 MiB. Then run `python scripts/run_all.py`. This runs audit, preparation, figures and models, reports, and validation. A working pdfLaTeX distribution is needed for the PDF; upload report/static/main.tex plus output/figures with the same relative folder structure to Overleaf for final compilation. The HTML is regenerated directly by script; it requires no server, build tool or internet connection to open.

The snapshot checksum is verified by the download script. Source changes stop reproduction rather than silently changing results. Raw data remain untouched. Every cleaning step is scripted. File and table counts are recorded in the audit. Code is contained in scripts, not displayed in reports.

## Script table
| Script | Purpose |
|---|---|
| 00_download.py | Retrieve and checksum source database |
| 01_audit.py | Counts, field missingness, dates and fee semantics |
| 02_build_provisional.py | Construct provisional move-level sample and row log |
| 03_analyze.py | Tables, seven figures, OLS and LPM |
| 04_reports.py | Offline HTML and LaTeX PDF |
| 05_validate.py | Sample, target, date, page and model checks |
| run_all.py | Run pipeline in order |

## Business statements
See documentation/proposal.md for the aspirational and provisional measurable statements. The current numeric target is three-year estimated market value, not transfer trading return. The binary target is first-year buying-club league-minute share at least 50%. Prescriptive optimization remains a proposal.

## AI use
OpenAI Codex wrote and ran code, prepared documentation, charts and draft interpretations. The user supplied the football recruitment objective, position-by-source-league insight, preferences and authorization to proceed autonomously. Counts, joins, row accounting and model/page consistency were checked. Final substantive review is pending. Prompt history is documented honestly; earlier conversation is a retrospective reconstruction, not an invented contemporaneous log.
