# Postmortem working sheet

Part 13 asks you to rate each task as **strong partner**, **useful with supervision**, or **left more to be desired**. Check three entries against the [prompt log](prompt_log.md), then use a specific exchange to support each rating and say what judgment or correction you supplied. Use the prompts below to write your six answers offline, about 500–800 words total. Save your own table and answers in `documentation/postmortem.md`.

| Task | Where to look in the record | Your rating and contribution |
|---|---|---|
| Brainstorming | Nov 30 retrospective record. The user framed recruitment as a business decision involving sporting performance and financial value. | |
| Problem statements | Dec 14 guided decisions. The chosen A+B framing kept scouting by source league and position. Club-dependent weights stayed in the prescriptive proposal. | |
| Data search | Dec 14 recency investigation. The user selected A to investigate a more recent source after questioning the 2021 cutoff. | |
| Data viability | Dec 14 extension. The sporting target's strongest numeric correlation became age at 0.194387. The three-year follow-up cutoff also limited eligible signing dates. | |
| Collection and provenance | Dec 14 recency audit. Twenty pinned CSVs were checked. Matching first returned no records because club IDs had incompatible types. | |
| Cleaning and preprocessing | Dec 7 review and Dec 14 guided decisions. Ambiguous keys were excluded and missing prior appearances were investigated as a coverage issue. | |
| Codebook | Dec 15 consolidation. The current codebook defines all 37 processed fields and distinguishes the two financial comparisons. | |
| Exploratory analysis | Nov 30 retrospective and Dec 14 guided decisions. The user asked whether leagues provide stronger options for defenders than wingers, and later asked to preserve detail with small-sample warnings. | |
| Prototyping visualizations | Dec 14 guided decisions and Dec 15 consolidation. Exact-fee plots, seven spending bands and quartiles gave different views of spending. | |
| Interactive HTML report | Dec 15 audit. The local one-file page was checked on mobile, with all cells and with an empty filter selection. | |
| Regression models | Dec 7 review. Post-signing context was removed from predictor inputs. Dec 14 versioned merge records the refit. | |
| Version control and GitHub | Commits dated Nov 30, Dec 7 and Dec 14–15 Pacific show the prototype, refinement, extension and consolidation. Add your actual publishing experience when complete. | |
| Replication package | Dec 15 deadline audit. Local master build checked PDF, HTML, workbook and current outputs. Use the final fresh-copy result after reviewing it. | |
| Static LaTeX report | Dec 15 deadline audit. Local compile and numeric checks succeeded. Add what happened during your Overleaf compile. | |
| Preparing the presentation | Dec 7 prototype and Dec 16 corrected slides. Rate the slide preparation you experienced. The Dec 9 announcement waived the recorded presentation. | |

Earlier conversations were reconstructed where the log says so. Check exact quotations against the log. Use one prompt you actually sent early and another for a comparable task later. Include your own review or account actions only after they happen.

## Six short answers

1. On which task did the assistant help the most, and what made it work?
2. Where did it fall shortest, and what did that cost you?
3. What mistake did you personally catch, how did you catch it, and what mistake did you nearly miss?
4. Which early and late prompts address comparable tasks, and how did your requests change?
5. What could you now do independently, and where would you still use help?
6. What would you tell the next student in three sentences?
