# Lag Phase

![Lag Phase: India's outbreaks in two records, the government's and the news](slides/media/cover.png)

**[Open the site](https://lag-phase.onrender.com/)** · [Check a story](https://lag-phase.onrender.com/check.html) · [What to fix, State by State](https://lag-phase.onrender.com/fix.html) · [The two records](https://lag-phase.onrender.com/two-records.html) · [The map](https://lag-phase.onrender.com/map.html?view=two-records) · [Demo video](https://youtu.be/iMyX7dbadco) · [Slides](https://lag-phase.onrender.com/lag-phase-deck.pdf)

## See it in two minutes

[![Watch the demo video](https://img.youtube.com/vi/iMyX7dbadco/hqdefault.jpg)](https://youtu.be/iMyX7dbadco)

**▶ [Watch the demo video](https://youtu.be/iMyX7dbadco)** (also on the [channel](https://www.youtube.com/@aksharaditabaghel6065/videos))

Project page: [Lag Phase on Devfolio](https://devfolio.co/projects/lag-phase-21a7)

**▶ [Watch the full video (3 min 41 s)](https://youtu.be/1Uwu1YSJU6c).** This second, fuller video (the tour of the site, the game and the fix list) took a minute or two longer to record than the first. Both are on the [channel](https://www.youtube.com/@aksharaditabaghel6065/videos).

| Open this | What you see |
|---|---|
| [The site](https://lag-phase.onrender.com/) | The story: India's outbreaks of 2026 in two records, the government's and the news |
| [Check a story](https://lag-phase.onrender.com/check.html) | A real news clipping, your guess, and a stamp with the government's row beside it |
| [What to fix](https://lag-phase.onrender.com/fix.html#Odisha) | A printable to-do list for each State's surveillance unit (88 items in 22 States) |
| [The map](https://lag-phase.onrender.com/map.html?view=two-records) | Government dots stop in October; the news rings keep coming |
| [How we read it](https://lag-phase.onrender.com/method.html) | Every check, every limit, and what the reviewers found |
| [Slides](https://lag-phase.onrender.com/lag-phase-deck.pdf) | The deck |

**An AI auditor for India's outbreak record.** India has two records of its outbreaks: the government's weekly report, and the news. Lag Phase makes AI read both and holds them side by side. It shows how long the government's record took to notice each outbreak, and which outbreaks in the news are not in it.

India's Integrated Disease Surveillance Programme (IDSP) has published a weekly report of disease outbreaks since 2009. Each outbreak row carries the date the outbreak started and the date it was reported. Lag Phase reads every weekly report on the government's list (the few whose links are dead, from the Internet Archive's saved copy) and measures the gap between those two dates: by year, state, district and disease.

Built solo for HackOdisha 6.0 (12 and 13 December 2026).

The name: in biology, the lag phase is the quiet stretch before growth takes off.

| The first screen | Where the outbreaks start |
|---|---|
| ![The first screen](slides/media/first-screen.jpg) | ![Three framed photographs with counts](slides/media/where-they-start.jpg) |


## What it found

<!-- findings:start -->
**The two records of 2026.**

- The press record holds 182 local outbreaks, read from the news in 10 languages; 76 come from news not in English.
- Of 124 from weeks the government record already covers, 89 are in it and **35 are not in the public weekly record**.
- For half of the outbreaks in both records, the news had reported it at least **44 days** before the government's weekly report was made.
- The districts usually told the programme as early as the press did: before the news in 25, the same day in 12, after it in 17. What comes late is the public record.
- In 13 outbreaks in both records where the press reported deaths: 83 deaths in the news (60 counting only what officials confirmed), 4 in the government's rows. A press count can be wrong; the site shows both.
- The government's public record ends on 11 October 2026. The press record has 41 outbreaks since then, with 3,492 people reported ill.

**The government record on its own, 2009 to 2026.**

- 904 weekly reports read, 28,229 outbreaks.
- Three in four outbreaks carry both dates: half were reported within 1 day.
- 25.2% are listed as "reported late" with no reporting date: half of those took **at least 13 days**.
- Those late-listed outbreaks hold 2,487 of the 6,411 deaths on record.
- The Dark Count: about 292 outbreaks have probably begun that the public record does not show yet (likely 170 to 520).

Printed from `site/data/` by `tools/readme_findings.py`. The press record is what six AI readers found in the news, not every story printed, and "not in the record" means the public weekly outbreak record: a State's own files may hold the outbreak.
<!-- findings:end -->

## What is in it

- **Two records.** India's outbreaks of 2026 in two records side by side: the government's weekly reports, and a press record that six AI readers built from the news in English, Hindi, Odia, Marathi, Malayalam and other languages, without sight of the government's reports. Plain code holds each press outbreak against the government record: in both, in the record as another disease, not in the public record, or reported after the public record ends. For outbreaks in both, it shows who had it first and how the death counts differ. Every entry links to the news report and to the government page.
- **Check a story.** A reporter's check you can play: a real news clipping from 2026, your guess whether the government's public record lists it, and a stamp with the answer and the government's row beside it. Or type a district or place. (`site/check.html`)
- **What to fix.** The audit turned into work: State by State, the outbreaks in the news to check and add to the public record, the rows where the news reported more deaths than the row prints, and the outbreaks reported since the record ends. Each State's list prints as one sheet, with the news page and the government page for every item.
- **Ask the record.** A page where a journalist or an official asks a question in plain words and an AI assistant (a free model reached through OpenRouter; each answer names it) answers from one file, `site/data/brief.md`, which a script prints from the site's data. It is told to answer only from that file and to say so when the answer is not there. The key stays on the server (`tools/ask_server.py` locally, `api/ask.js` when hosted).
- **The Dark Count.** A live estimate of how many outbreaks have begun in India that the public record does not show yet, built from seventeen years of measured delays and tested by hiding past reports and counting what later ones revealed.
- **Who reported at all.** From the first page of every report: how many States sent in a weekly report. About thirty of 36 answered each week in 2019; about seventeen do now, and "nothing to report" returns have almost stopped.
- **Press against record.** An AI model searched the news for outbreaks reported with deaths, without sight of the weekly reports; plain code then looked each one up in the record. Some are there, some are there under another name (cholera in Jajpur, Odisha, in June 2025 is filed as food poisoning with no deaths), and some are not there at all. Every entry links to the press page and to the government page.
- **A map** where every outbreak appears the day it began and stays dark until the day it was reported.
- **A district lookup.** Type a district: its record, its case files, and a link from each case to the page of the government report it was read from.
- **Three clocks.** Start to reporting (printed for outbreaks reported on time), a floor for outbreaks listed as "reported late" (the report prints no date for them), and how long after each week the report itself was made (from the date stored inside each PDF).
- **A blind-spot score**, tested on years it never saw: which districts and diseases are most likely to be reported slowly next. Built from reports up to 2022 and checked once against 2023 onwards. The test table is on the site, including where the score falls short.
- **An open dataset.** One row per outbreak, with the file and page it came from, a flag on every repair, and a reason on every row left out.
- **It can keep reading.** One command (`tools/update.py`) fetches each new report from the government list, reads it with the same reader, runs the tests and rebuilds every number. It is run by hand for now; the weekly schedule is written and not switched on yet. A second check rebuilds every number from the raw rows and fails if any number in the repository is not what the code produces.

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
tools/read_week_headers.py   the week each report says it covers, from the line printed at its top
tools/merge_readings.py  settle two readings of the same reports cell by cell (the value that can be checked wins)
tools/nowcast.py         the Dark Count and its test (about two minutes)
tools/read_reporting_status.py   how many States sent a report each week, from page 1 of every report
tools/read_full_notes.py  recover each outbreak's full note for 2016 onward from the words on the page
tools/read_notes.py      the setting, the source and the lab result named in each outbreak's note, by fixed rules
tools/press_check.py     look up press-reported outbreaks (data/press_outbreaks.json) in the record
tools/two_records.py     hold the press record of 2026 (data/press_record_2026.json) against the government record
tools/check_press_links.py   open every source page of the press record and write down which opened
tools/check_press_sources.py open every source page again, with no AI model, and look for the place and the count each entry gives
tools/make_brief.py          print site/data/brief.md, the one file the Ask assistant answers from
tools/ask_server.py          serve the site and answer POST /api/ask (the key is read from the environment, never from the repository)
tools/fix_list.py            the What to fix list, State by State, from the two records (site/data/fix_list.json and a CSV)
tools/fetch_press_headlines.py   the headline each news page gives for itself, in its own script (no model writes them)
tools/make_row_picture.py    cut one outbreak's row out of the government page it was printed on (the Indore row on the front page)
tools/readme_findings.py     print the "What it found" block of this README from the data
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
python3 tools/nowcast.py
python3 tools/press_check.py
python3 tools/two_records.py                             # the two records of 2026; gives the same output with or without the reports
python3 tools/readme_findings.py                        # prints the numbers in this README from the data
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
- `data/nowcast.json`: the Dark Count, week by week and state by state, with every test run.
- `data/press_outbreaks.json`: the press-reported outbreaks, each with its source page; `data/press_check.json`: what the record holds for each.
- `data/press_record_2026.json`: the press record of 2026, one entry per outbreak with its source page; `data/two_records.json`: each entry held against the government record; `data/two_records_second_look.json`: what the search of every page of the year's reports found for each outbreak not matched (saved so the numbers can be rebuilt without the 500 MB of reports); `data/two_records_checked.json`: who read those pages and what they showed; `data/press_links.json`: which source pages opened; `data/press_sources_check.json`: for every entry, whether its news page names the place and carries the count; `data/press_headlines.json`: the headline and paper name each news page gives for itself; `data/press_sources_read_by_eye.json`: the 21 entries that check left open, each page opened and read, with what it says and the two counts corrected to what the page prints; `data/press_record_checked_by_hand.json`: the three headline cases whose sources were read again, with what the pages say.
- `data/outside_findings.json`: figures quoted from published work by others, each with its source.
- `data/readings/`: the two full readings of the reports that `data/outbreaks_raw.csv` was settled from.
- `data/report_weeks.json`: the last day of the week printed at the top of each report.
- `data/check_sample.csv`, `data/check_result.json`: the rows drawn for the check against the original pages, what the second reading saw, and the result.
- `site/data/lag-phase-outbreaks.csv`: the cleaned table as offered for download on the site.

## Sources and credits

See [CREDITS.md](CREDITS.md).

## How AI was used

The idea, the question, the story, the look and the video are the builder's. The code in this repo was written with Claude (Anthropic) under his direction, and that is said here plainly.

No AI model writes any number on the site, on purpose: every number is computed by the scripts in `tools/` from the government's own reports, and the check job fails if a number in the repository is not what the code produces. The blind-spot score and the Dark Count are plain arithmetic that anyone can read.

AI did five jobs around that code, each labelled where it appears and each checked:

1. **A second reader.** Claude Opus re-read sampled rows from pictures of the original pages without seeing what the reader had got ("How we checked the reading" on the site).
2. **A news reader.** Claude Sonnet searched the web for press-reported deadly outbreaks, told not to open the weekly reports. Its list, with a source page for every entry, is `data/press_outbreaks.json`; the comparison with the record is code, and every "not found" was read by eye on the government pages.
3. **Six readers of the news, for the second record.** Six Claude Sonnet models each took one part of the country and read the news of 2026, in English and in local languages, for local outbreaks, told not to open the weekly reports. Their list, with a source page for every entry, is `data/press_record_2026.json`. This is the one part of the project that only a language model can do: no script reads an Odia or Marathi news story and works out which outbreak it is about. The matching with the government record is plain code, and every outbreak the code did not find was looked for a second way and the pages read.
4. **Reviewers told to break the findings.** Each headline finding was handed to two AI reviewers with the instruction to refute it from the data. What they found, and what changed, is on the "How we read it" page.
5. **The Ask page.** The one place on the site where a model speaks: it answers questions from `site/data/brief.md` only, and the page says it can be wrong.

## Licence

Code: MIT. The outbreak reports are published by the Government of India (IDSP, National Centre for Disease Control). District and state boundaries are from geoBoundaries under the Open Database License; `data/districts.csv`, `data/states.csv` and `site/data/india_states.json` are derived from them and stay under that licence.
