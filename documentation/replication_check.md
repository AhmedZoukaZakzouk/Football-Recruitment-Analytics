# Fresh-copy replication check

December 16, 2026 Pacific. A fresh local clone of the staged repository started without raw downloads or processed data. Running `python scripts/run_submission.py` downloaded and checked the primary database, historical supplement and pinned newer CSVs, then rebuilt the original and extended cohorts and the report deliverables. The master command exited successfully in 98.8 seconds, including downloads, in the project's Python and TeX environment.

The recreated HTML, summary, model coefficients and league-by-position table matched the current files byte for byte. The PDF text matched. Validation checks matched, including the disclosed strict correlation threshold flag. The validation receipt's progress wording differed between versions. The GitHub-hosted copy and Pages still need signed-out checks once published.

The staged Git history retains dates, authors and messages from the earlier project commits for the included files. Exporting those paths assigns new commit IDs. Raw snapshots and working tables with source linkage keys remain outside the staging history.
