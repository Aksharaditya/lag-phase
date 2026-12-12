# Lag Phase

**Every outbreak map shows where the disease is. This one shows how long it took anyone to notice.**

India's Integrated Disease Surveillance Programme (IDSP) has published a weekly report of disease outbreaks since 2009. Each outbreak row carries the date the outbreak started and the date it was reported. Lag Phase reads every weekly report on the government's list (the few whose links are dead, from the Internet Archive's saved copy) and measures the gap between those two dates: by year, state, district and disease.

Built solo for HackOdisha 6.0 (12 and 13 December 2026).

The name: in biology, the lag phase is the quiet stretch before growth takes off.

## What is in it

- **A map** where every outbreak appears the day it began and stays dark until the day it was reported.
- **A district lookup.** Type a district: its record, its case files, and a link from each case to the page of the government report it was read from.
- **Three clocks.** Start to reporting (printed for outbreaks reported on time), a floor for outbreaks listed as "reported late" (the report prints no date for them), and how long after each week the report itself was made (from the date stored inside each PDF).
- **A blind-spot score**, tested on years it never saw: which districts and diseases are most likely to be reported slowly next. Built from reports up to 2022 and checked once against 2023 onwards. The test table is on the site, including where the score falls short.
- **An open dataset.** One row per outbreak, with the file and page it came from, a flag on every repair, and a reason on every row left out.
- **It keeps reading.** A weekly job fetches each new report from the government list, reads it with the same reader, runs the tests and republishes. A second job rebuilds every number from the raw rows on each change and fails if any number in the repository is not what the code produces.

## What it measures, and what it does not

The reports list outbreaks in two ways, and this project never mixes them without saying so.

| Kind | What the report prints | What we can say |
|---|---|---|
| Reported on time | date of start and date of reporting | the delay, in days |
| "Reported late" | date of start only | the delay was **at least** the gap between the start and the Monday of the week of the report that finally listed it |

So every figure for late outbreaks is a floor. The true delay is that long or longer.

Things this project cannot tell you, and does not claim to:

- **It is not an early-warning system.** The weekly reports are published weeks after the events.
- **Start dates are filled in afterwards** by the people investigating, and "date of reporting" is not defined in the reports. We measure what the record says.
- **Outbreaks nobody reported are not in the data.** The slowest places may be the ones that look quiet.
- Many outbreaks on the on-time list show the same start and reporting date. The site states that share openly instead of guessing how many are real.
- Some weekly reports are no longer on the government site. They were read from the Internet Archive's copy; the list is on the "How we read it" page.

## How it works

```
tools/fetch_reports.py   download every weekly report listed on the IDSP site (about 500 MB, kept outside the repo)
tools/fetch_from_archive.py  fetch the few reports whose link is dead from the Internet Archive's saved copy
tools/parse_reports.py   read every outbreak row from every report: one row per outbreak, with a flag for anything repaired
tools/make_geo.py        district centre points and a light outline of India from open boundary data
tools/build_data.py      clean the rows, group the diseases, place the districts, work out every number
tools/blindspot.py       the blind-spot score and its test on unseen years
tools/update.py          the weekly job: read only the reports that are new on the government list, then rebuild
tools/sample_for_check.py, tools/blind_check.py, tools/score_check.py   the check of the reading against the original pages
tests/                   tests for dates, week numbers, disease names, district spellings and the sums
.github/workflows/       weekly read, check on every change, publish the site
site/                    the pages; they read the numbers from site/data/ and contain no numbers of their own
```

The reports changed layout several times in seventeen years (date formats, merged cells, cases and deaths in one cell, dates stored as spreadsheet serial numbers with day and month swapped). `tools/parse_reports.py` handles each of these and writes a flag on every row it had to repair. Rows it cannot trust are kept in `data/outbreaks.csv` with the reason they were left out of the sums; nothing is silently dropped.

## Run it yourself

Needs Python 3.10 or newer.

```bash
pip install -r requirements.txt
python3 tools/fetch_reports.py ../cache/idsp_pdfs        # about 20 minutes, polite pacing
python3 tools/fetch_from_archive.py ../cache/idsp_pdfs   # reports whose government link is dead, from the Wayback Machine
python3 tools/parse_reports.py ../cache/idsp_pdfs data/outbreaks_raw.csv   # safe to stop and re-run; it resumes
python3 tools/build_data.py
python3 tools/blindspot.py
python3 -m unittest discover tests
python3 -m http.server -d site 8000                      # then open http://localhost:8000
```

Reading all the reports takes about an hour. To change only the counting, skip the first three steps: the raw rows are in `data/outbreaks_raw.csv`.

```bash
python3 tools/update.py ../cache/idsp_pdfs               # what the weekly job runs: new reports only
```

`tools/make_geo.py` only needs running again if the boundary files change; its outputs are in the repo.

## Data

- `data/outbreaks_raw.csv`: one row per outbreak exactly as read, with the report file and page it came from.
- `data/outbreaks.csv`: the cleaned table. `kind` is `on_time`, `late` or `left_out`; `left_out_because` gives the reason.
- `data/summary.json`: every number shown on the site, each with the count of outbreaks behind it.
- `data/unmatched_districts.csv`: district names that could not be placed on the map (they are drawn at the centre of their state and marked).
- `data/blindspot.json`: the score for every district, state and disease group, with the full test.
- `data/check_sample.csv`, `data/check_result.json`: the rows drawn for the check against the original pages, what the second reading saw, and the result.
- `site/data/lag-phase-outbreaks.csv`: the cleaned table as offered for download on the site.

## Sources and credits

See [CREDITS.md](CREDITS.md).

## How AI was used

The idea, the question, the story, the look and the video are the builder's. The code in this repo was written with Claude (Anthropic) under his direction, and that is said here plainly.

There is no AI model inside the site, on purpose. Every number is computed by the scripts in `tools/` from the government's own reports; none was written by hand or by a language model, and the check job fails if one is. The blind-spot score is plain arithmetic that anyone can read in `tools/blindspot.py`.

AI was used in one more place, and it is labelled where it appears: the second, blind reading of sampled rows against pictures of the original pages (see "How we checked the reading" on the site).

## Licence

Code: MIT. The outbreak reports are published by the Government of India (IDSP, National Centre for Disease Control). District and state boundaries are from geoBoundaries under the Open Database License; `data/districts.csv`, `data/states.csv` and `site/data/india_states.json` are derived from them and stay under that licence.
