# First to Notice

**Three numbers on a bank's savings page changed. The headline did not. Who notices first?**

A dated watch on eleven Malaysian wallets and digital banks, and on eleven vendors that sell them loyalty, referral and message tools. Each entry says what changed, from what to what, who gains, why it matters and what to do next. Everything is real and can be checked.

**[Open the site](https://first-to-notice.vercel.app)** | [Live dashboard in NusaBI](https://first-to-notice.vercel.app/report) | [Weekly digest](site/public/files/weekly-digest-2026-w52.pdf) | [Monthly report](site/public/files/monthly-report-2026-12.pdf) | [Slides](site/public/files/stakeholder-briefing.pptx) | [Excel tracker](site/public/files/market-tracker.xlsx)

![The opening page: two copies of one savings page, with the changed numbers circled in red](docs/home.webp)

## What came out

| Question | Answer |
| --- | --- |
| Does the banner tell you what you earn? | No. Ryt Bank kept "up to 4%" while its basic rate went from 3.00% to 2.05%. RM30,000 without the monthly tasks earns RM615 a year instead of RM900 |
| Is 6% better than 4%? | Not over a year. The 6% lasts three months and pays RM900 on RM30,000. The 4% fixed deposit with 1% back pays RM1,500 |
| What do the banks pay people to do? | GXBank: borrow, 6 of its 13 newest campaigns, against none of 6 in early 2024. AEON Bank: collect stamps. Ryt Bank: try something for the first time. Boost: enter a draw |
| Do sign-up rewards still exist? | Less and less. Three platforms cut them within a year, and two now ask for a first use |
| Does an end date mean the end? | Rarely. One promotion has had seven. GXBank published 32 extensions and 2 early ends |
| What do solution partners say? | Seven of eleven now say "AI agent" on the front page. In September 2023 none did |

## What is here

| Folder | Content |
| --- | --- |
| [`watch/`](watch) | The sources, the log, the campaigns, the partner profiles, the savings rules, and the scripts that collect, build, verify and run every week |
| [`data/`](data) | The tables: 57 changes with their evidence, 137 campaigns, rates, release notes, vendor pages, payment figures |
| [`reports/`](reports) | The generators of the Excel tracker, the two PDFs, the slides and the charts |
| [`nusabi/`](nusabi) | The dashboard for [NusaBI](https://nusabi.vercel.app), the business intelligence tool I built: eight tables, 17 measures, five pages. The reading mode, the timeline and the before-and-after list are new, and [`reader.patch`](nusabi/reader.patch) holds their source |
| [`pages/`](pages), [`site/`](site) | The website without a framework, with a calculator, a comparison tool and a searchable library |
| [`drafts/`](drafts) | What the Monday run found, waiting for a person to check |
| [`tests/`](tests), [`site/tests/`](site/tests) | The figures in the text against the data, the browser calculator against the Python code, the Excel file against both |

## How an entry is proved

An entry needs two dated copies of the same page: the last with the old text and the first with the new. Older copies come from [Common Crawl](https://commoncrawl.org). The table keeps the exact place of both records, so anyone can fetch them again:

```bash
python -m watch.verify RY-01
# RY-01  old text 2026-06-13 found, new text 2026-08-10 found
```

## The weekly rhythm

Every Monday at 8:07 in Kuala Lumpur, a [workflow](.github/workflows/monday.yml) reads 31 pages, compares the numbers and dates with last week, adds app releases and offers that are about to end, and opens an issue with a checklist. It decides nothing. A person opens each page, scores the impact and writes the entry.

## Run it

```bash
pip install -e ".[dev,reports]"
python -m watch.collect      # the cache, about 15 minutes the first time
python -m watch.build        # data/
python -m nusabi.report      # the dashboard
python -m reports.tracker    # Excel
python -m reports.pdfs       # the digest and the monthly report, needs Chrome
node reports/deck.js         # the slides, needs pptxgenjs
python -m pages.build        # the website
pytest

cd site && npm install && npm run build && npm test
```

## Rules and limits

* Only pages that anyone can open. No login, no personal data. If a site's robots.txt says no, the script does not read it.
* The repository holds facts, dates, pointers and my own words. The text of the pages stays in a local cache that git ignores.
* The archive passes by about once a month, so a change can be older than the day it was seen. Boost's pages were rarely archived between May 2024 and October 2025.
* The terms of the 6% offer could not be opened, so its limits are unknown. The Boost suspension comes from press reports: Lowyat.NET (16 December 2026), Malay Mail and SoyaCincau (25 December 2026).
* Ad counts are for Google only. Site ranks come from the [Tranco](https://tranco-list.eu) list. Payment figures and the policy rate are from Bank Negara Malaysia, partly through [data.gov.my](https://data.gov.my).
* The impact score is a judgement with a written rule, not a measurement.

Independent work, not linked to the companies named here, and not financial advice. Built with an AI coding assistant. The code is under the [MIT licence](LICENSE). Names and trademarks belong to their owners.
