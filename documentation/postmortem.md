# Football Recruitment Postmortem

**1. Where AI helped most**

AI helped me most with the coding and analysis. It wrote and ran the code that turned the data into results I could review. It also gave me several ways to frame the analysis and explained the trade-offs, which helped me decide what fit the football question I wanted to answer. One example was deciding how to handle playing contribution and market value. I chose to show them separately and together, then leave the weighting to the club in the prescriptive part. That made sense to me because a club that needs a starter immediately may value first-year minutes differently from a club that can bring a player along more slowly.

**2. What frustrated me most**

The most frustrating part was learning how to upload the project to GitHub. I could see the files on my laptop, but I couldn’t tell whether the commits had reached the online repository. It took several attempts before the files appeared on GitHub. The GitHub Desktop screen said “No local changes,” while I was still trying to figure out whether the files were online. I learned that the local changes screen and the repository page answer different questions. Seeing the README and folders in my browser was the check that finally showed me the upload had worked.

**3. A gap I caught**

The original framing was too broad for the scouting question I had in mind. A league might be a good place to recruit defenders and offer fewer promising options for wingers. A league-wide average could hide that difference. I asked to compare recruitment outcomes by source league and position together so the results would be more useful to a sporting director filling a specific role.

I almost missed that the initial dataset stopped at the 2020/21 season even though newer transfer records were publicly available. I questioned that cutoff, and checking a newer source let us add 492 signings across the 2021/22 and 2022/23 seasons.

**4. How my prompts changed**

Early, I asked, “we need to frame the football problem as a business problem, optimizing revenue and performance without sacrificing either etc”. Later, I asked, “what about position? some leagues may be better for buying better defenders compared to wingers”. My first prompt set a broad business objective. The later prompt turned it into a specific scouting comparison by asking how recruitment outcomes varied by source league and position together.

**5. What I could do independently**

I could now make the main project decisions and design the workflow myself. I would still need help writing the code, processing the data, and running the analysis. I could start with the decision the sporting director faces, choose which outcomes to compare, and break the work into data checks, analysis and reporting. I would still want help translating that plan into Python and checking that the code applied the same rules across the different cohorts.

**6. Advice for the next student**

Start with one small question you can answer with the data you already have, then build from there. I started with too broad a scope and spent a lot of time going back and forth to make it realistic, which made the work harder to organize. Expand the project once the first analysis works and you can explain what it tells you.

## Task ratings

| Task | Rating | Evidence | What I supplied or caught |
|---|---|---|---|
| Brainstorming | Strong partner | Early discussion identified playing contribution and financial value as two recruitment outcomes. | I framed the problem around balancing performance and revenue. |
| Problem statements | Useful with supervision | The December 14 review separated descriptive and predictive questions from club-specific prescriptive weights. | I chose the combined recruitment and scouting framing and kept the club context flexible. |
| Data search | Useful with supervision | The recency review found a newer public transfer supplement. | I questioned why the original data stopped in 2021. |
| Data viability | Useful with supervision | The extension checked three-year follow-up and flagged the 0.194 sporting correlation. | I asked whether 2024/25 and 2025/26 could be included. |
| Collection and provenance | Useful with supervision | The source audit pinned and checksummed the supplement files. | I chose to investigate a more recent source. |
| Cleaning and preprocessing | Strong partner | The missing-coverage review compared players with and without prior appearance records. | I chose to examine the coverage gap alongside the primary results. |
| Codebook | Strong partner | The codebook documented the separate contribution and estimated value measures. | I chose to keep both financial comparisons. |
| Exploratory analysis | Strong partner | The analysis compared recruitment outcomes by source league and position. | I asked whether a league could offer better defender options than winger options. |
| Visualization prototypes | Strong partner | The analysis used exact-fee plots, spending bands and quartiles. | I wanted detailed comparisons with small-sample cautions. |
| Interactive HTML report | Strong partner | The explorer filters by position, source league, age and spending. | I asked to retain position detail and flag misleading rankings from small samples. |
| Regression models | Strong partner | The two models estimated later valuation and the chance of substantial first-year minutes. | I chose to keep the sporting and financial outcomes separate for prediction. |
| Version control and GitHub | Useful with supervision | GitHub Desktop and the local bundle eventually uploaded the existing commits. | I worked through the upload and checked the files in my browser. |
| Replication package | Strong partner | A clean local copy downloaded the inputs and rebuilt the analysis and reports. | I asked to preserve the code and data workflow required by the project instructions. |
| Static LaTeX report | Strong partner | The Overleaf source ZIP compiled to a 22-page PDF with 13 figures. | I uploaded the ZIP, compiled it in Overleaf and shared the export for checking. |
| Preparing the presentation | Unrated | The course announcement waived the self-recorded presentation. | I left this task unrated. |
