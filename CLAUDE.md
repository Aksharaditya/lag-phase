# Lag Phase: HackOdisha 6.0 (solo entry)

**One line:** Every outbreak map shows where the disease is. This one shows how long it took anyone to notice.

India's disease surveillance programme (IDSP) has published a weekly report of every outbreak since 2009: 904 PDFs. Each row has the date the outbreak started and the date it was reported. Nobody has added up the gap for the whole country; a 2025 Lancet Regional Health paper wrote that it could not be calculated. Lag Phase reads every report and measures it.

The name: in biology the lag phase is the quiet time before growth takes off. The outbreak is already growing; the system is the one still in its lag phase.

## Clock (IST). Run `date` before any time maths.
- Submissions close **Sun 13 Dec 2026, 18:00** on Devfolio (extended from 12:00; the builder said so at 01:05 on 13 Dec). Needs: repo link, demo video, PPT.
- First complete submission by **Sun 14:00**, then fixes until 17:00.
- All code must be written inside the hackathon window (it is: first commit Sat 12 Dec 17:40).

## Two records (agreed 13 Dec, 11:15: this is now the front)
India's outbreaks of 2026 in two records: the government's weekly reports, and a press record built by six AI readers from the news in 10 languages. `tools/two_records.py` holds each press outbreak against the government record and writes `site/data/two_records.json`. Page: `site/two-records.html` (Main Chat's). Words allowed: "not in the public weekly record". Never "hidden", "covered up", "undetected" or "first".

## The front before that (agreed 13 Dec, 01:20; still on the site below Two records)
"An AI auditor for India's outbreak record." The first screen is instruments, not an article: the Dark Count, Press against record (Jajpur 2025 first), and the district look-up. The story sits below.

## What the full read shows
Read every number from `site/data/*.json`; these are only for orientation (13 Dec, final reading).
- 904 reports, 28,229 outbreaks. Three in four carry both dates: half reported within 1 day. One in four is listed late with no reporting date: half took at least 13 days.
- Dark Count: about 292 outbreaks begun and not yet in the public record (likely 170 to 520).
- Press against record: of 30 press-reported deadly outbreaks, 22 are in the record, 2 under another name, 6 not there.
Do not put any number on screen that does not come from `data/`.

## Who does what
- **Main chat:** data (download, parsing, cleaning, geocoding), every number and every sentence about what the data means, the "how we read it" page, README, credits, publishing. Nobody else rewords numbers.
- **Better ui chat:** the story front page and the site shell (layout, type, colour, components).
- **Animations chat:** the map where each outbreak stays dark from its start date until its report date, and motion on the story page.
- The builder owns the idea, the story, the look, the video and the final calls. He directs the look himself.

## Files
- `tools/fetch_reports.py`: downloads the reports into a cache outside the repo (`../cache/idsp_pdfs`, 500 MB, never commit it).
- `tools/parse_reports.py`: reads every outbreak row. One report at a time, saves after each, resumes after a power cut.
- `data/outbreaks_raw.csv`: one row per outbreak, with flags for anything repaired or suspect.
- Site code goes in `site/` (static, no build step needed to view it).

## Look (the builder's direction, 12 Dec)
Red and black. Dread, not spookiness: these are real outbreaks in which real people died.
- Near-black background, no white anywhere, one dull blood red, fog-grey text.
- One thing per screen, centred, with empty dark above it.
- Monospace for dates and the official outbreak codes (for example `JH/SBG/2022/13/104`); they read as case files and they are real.
- References he named: the films Obsession (2026) and Resident Evil (2026) for mood only. Nothing from the game or the films may be used: no logos, names, music or footage.

## Rules that are not negotiable
- **Every number has a source in `data/` and a caveat where one applies.** Late rows are "at least N days", never "N days".
- **Say what is measured and what is not.** This is not an early-warning system; the reports come out about two months late.
- **No secrets in the repo.** No API keys are needed for the core.
- **Commit by path, never `git add -A`** (several chats share the folder). Run `git status` first.
- **Commit often.** The laptop has no battery and has cut out once already.
- **The laptop is weak and has no working fan.** One heavy process at a time, no parallel builds or renders, no heavy headless-browser runs. This is about heat, not cost.
- **Do not publish or push anywhere without the builder's yes.**
- Plain, standard English everywhere. Label anything AI-made in the video credits; note AI-written code in the README.
