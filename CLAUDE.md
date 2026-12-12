# Lag Phase: HackOdisha 6.0 (solo entry)

**One line:** Every outbreak map shows where the disease is. This one shows how long it took anyone to notice.

India's disease surveillance programme (IDSP) has published a weekly report of every outbreak since 2009: 904 PDFs. Each row has the date the outbreak started and the date it was reported. Nobody has added up the gap for the whole country; a 2025 Lancet Regional Health paper wrote that it could not be calculated. Lag Phase reads every report and measures it.

The name: in biology the lag phase is the quiet time before growth takes off. The outbreak is already growing; the system is the one still in its lag phase.

## Clock (IST). Run `date` before any time maths.
- Submissions close **Sun 13 Dec 2026, 12:00** on Devfolio. Needs: repo link, demo video, PPT.
- First complete submission by **Sun 09:00**, then fixes until 11:00.
- All code must be written inside the hackathon window (it is: first commit Sat 12 Dec 17:40).

## What the first sample showed (35 of 904 reports, rough parser, not hand-checked)
- About two outbreaks in three are reported on time: typically 2 days after they start.
- About one in three is listed as "reported late": at least 3 weeks, typically. For these the report gives no reporting date, which is why the journal team could not compute it.
- On-time reporting looks faster after the 2021 reporting system (about 1 day in 2023-2026).
These numbers are placeholders until the full read and the hand-check are done. Do not put any number on screen that does not come from `data/`.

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
