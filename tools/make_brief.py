#!/usr/bin/env python3
"""Write site/data/brief.md: everything the "Ask" assistant is allowed to know.

The assistant on the site answers questions from this one file and nothing else. Every number in it is
printed from site/data/ by this script, so the assistant cannot say a number the site does not hold.
It is also a plain summary anyone can read or paste into another AI assistant.

    python3 tools/make_brief.py
"""
import datetime as dt
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, '..', 'site', 'data')
load = lambda name: json.load(open(os.path.join(SITE, name)))
n = lambda x: '{:,}'.format(int(round(x)))


def day(iso):
    d = dt.date.fromisoformat(iso)
    return '%d %s %d' % (d.day, d.strftime('%B'), d.year)


def main():
    s, t, c, f = load('summary.json'), load('two_records.json'), load('nowcast.json'), load('fix_list.json')
    a, w, d = s['all'], t['who_had_it_first'], t['deaths']
    out = []
    p = out.append
    p('# Lag Phase: the brief (made %s)\n' % day(t['made_on']))
    p('Lag Phase is an audit of India\'s public outbreak record. India has two records of its outbreaks: the weekly outbreak reports of the government\'s Integrated Disease Surveillance Programme (IDSP), and the news. Lag Phase reads both and holds them side by side. Built by one person for HackOdisha 6.0, 12 and 13 December 2026.\n')

    p('## Words to use, and words not to use')
    p('- "Not in the record" always means: not in the public weekly outbreak reports. A State\'s own files, or the national programme for that disease, may hold the outbreak.')
    p('- Never say an outbreak was hidden, covered up, undetected or unknown, never say the government lied, and never say this project was the first to do anything.')
    p('- Outbreaks listed as "reported late" print no reporting date. Their delay is a floor: say "at least N days".')
    p('- A press count can be wrong. Where officials confirmed a count, give both.')
    p('- This is not an early-warning system. The weekly reports are published about two months after the events.\n')

    p('## The two records of %d' % t['year'])
    p('- The government record: the weekly outbreak reports. The newest covers the week ending %s.' % day(t['record_ends']))
    p('- The press record: %s local outbreaks that six AI readers (Claude Sonnet models) found in the news of %d in %d languages, told not to open the government reports. %s come from news not in English. Every entry has a link to its news page. It is what the readers found, not every story printed.'
      % (n(t['press_record_outbreaks']), t['year'], len([k for k in t['source_languages'] if k != 'not stated']), n(t['from_sources_not_in_english'])))
    p('- Plain code, no AI, holds each press outbreak against the government record: same State, district and kind of illness, and the government note names a place the news named (spellings compared by sound: "Poonia Devli" in the news is "Puniya Devari" in the report).')
    p('- Of %s press outbreaks from weeks the government record covers: %s are in the record (%s in both, %s listed as another disease) and %s are not in the public weekly record.'
      % (n(t['could_be_judged']), n(t['in_the_record']), n(t['in_both']), n(t['under_another_name']), n(t['not_in_the_record'])))
    p('- %s are too recent to judge (the record may still list them late). %s were reported after the record ends, with %s people reported ill.'
      % (n(t['too_recent_to_judge']), n(t['after_the_record_ends']), n(t['cases_reported_after_the_record_ends'])))
    p('- Who had it first: for half of the outbreaks in both records, the news had reported it at least %s days before the government\'s weekly report was made. But the districts usually told the programme as early as the press did: before the news in %s, the same day in %s, after it in %s. What comes late is the public record.'
      % (n(w['press_ahead_of_the_report_days_median']), n(w['reported_to_the_programme_before_the_press']), n(w['same_day']), n(w['press_before_the_reporting_date'])))
    p('- Deaths: in %s outbreaks in both records where the press reported deaths, the news counts %s deaths (%s counting only what officials confirmed) and the government rows print %s. The record prints deaths as known the week the outbreak was listed and is rarely updated.\n'
      % (n(d['outbreaks_with_press_deaths']), n(d['press']), n(d['press_counting_only_what_officials_confirmed']), n(d['record'])))

    p('## Three cases')
    for o in t['outbreaks']:
        if o.get('sources_read_again'):
            row = (o.get('record_rows') or [{}])[0]
            p('- **%s, %s.** %s %s' % (o['district'], o['state'], o['sources_read_again']['what_the_sources_say'],
                                      ('Government row %s lists it as %s: %s cases, %s deaths; that weekly report was made on %s.'
                                       % (row.get('uid'), ', '.join(o.get('record_calls_it') or []), n(o.get('record_cases') or 0), n(o.get('record_deaths') or 0), day(o['report_made_on'])))
                                      if row.get('uid') else 'Verdict: %s.' % o['verdict']))
    p('')

    p('## What to fix (page: fix.html)')
    k = f['counts']
    p('The audit as a list each State surveillance unit can act on: %s items in %s States. %s outbreaks in the news to check and add to the public record; %s rows where the news reported more deaths than the row prints; %s listed as another disease; %s reported since the public record ends. Each item is something to check, not a finding.'
      % (n(f['items_in_all']), n(len(f['states'])), n(k['add']), n(k['deaths']), n(k['name']), n(k['since'])))
    p('Items by State:')
    for st in f['states']:
        p('- %s: %s outbreaks in the news to check and add; %s rows where the news reported more deaths than the row prints; %s listed as another disease; %s reported since the public record ends.'
          % (st['state'], st['add'], st['deaths'], st['name'], st['since']))
    p('')

    # Every press outbreak, State by State, and inside each State sorted under its one verdict. A small model
    # asked "what is not in the record in Odisha?" reads the answer off one heading, with its count, instead of
    # picking rows out of a long table by a column (it got that wrong: it added the too-recent ones).
    groups = [('not in the record', 'NOT IN THE PUBLIC WEEKLY RECORD'),
              ('in both', 'IN BOTH RECORDS'),
              ('under another name', 'IN THE RECORD, LISTED AS ANOTHER DISEASE'),
              ('too recent to judge', 'TOO RECENT TO JUDGE (the record may still list it late; this is not "not in the record")'),
              ('after the record ends', 'REPORTED AFTER THE PUBLIC RECORD ENDS (cannot be judged yet; this is not "not in the record")')]
    p('## Every press outbreak, State by State, under its verdict')
    p('Each outbreak has exactly one verdict. Each line below is ONE outbreak; a district can have several outbreaks in the year, and their numbers must never be mixed.')
    states = sorted(set(o['state'] for o in t['outbreaks']))
    for st in states:
        mine = [o for o in t['outbreaks'] if o['state'] == st]
        p('### %s: %s press outbreaks' % (st, n(len(mine))))
        for verdict, title in groups:
            those = sorted((o for o in mine if o['verdict'] == verdict), key=lambda o: o['first_press_date'])
            p('%s, %s: %s' % (st, title, n(len(those)) if those else 'none'))
            for o in those:
                row = (o.get('record_rows') or [{}])[0]
                ill = o.get('cases_reported')
                deaths = '%s deaths in the news' % (o.get('deaths_reported') or 0)
                if o.get('deaths_official') is not None and o.get('deaths_reported'):
                    deaths += ' (%s confirmed by officials)' % o['deaths_official']
                gov = ('Government row %s prints %s cases and %s deaths.' % (row['uid'], n(o.get('record_cases') or 0), n(o.get('record_deaths') or 0))
                       if row.get('uid') else 'No government row.')
                p('- %s district, %s: %s. First news report %s. %s. %s, %s. %s' % (
                    o['district'], st, (o.get('place') or 'place not named')[:80], day(o['first_press_date']), (o.get('disease') or 'illness not named')[:70],
                    '%s people ill' % n(ill) if ill is not None else 'number ill not given', deaths, gov))
    p('')

    p('## The government record on its own, %s to %s' % (s['first_week'][:4], s['last_week'][:4]))
    p('- %s weekly reports read; %s outbreak rows read; %s outbreaks used.' % (n(s['reports_read']), n(s['rows_read']), n(a['outbreaks'])))
    p('- %s outbreaks carry both dates (start and reporting): half were reported within %s day, %s%% within 7 days.' % (n(a['on_time']), n(a['on_time_median_days']), a['on_time_within_7_days_pct']))
    p('- %s outbreaks (%s%%) are listed as "reported late" with no reporting date: half took at least %s days, one in ten at least %s days.' % (n(a['late']), a['late_share_pct'], n(a['late_median_at_least_days']), n(a['late_p90_at_least_days'])))
    p('- At least %s%% of all outbreaks took more than 7 days to be reported. The 7-1-7 target (Frieden and others, The Lancet, 2021) asks for detection within 7 days, notification within 1 day and first response within 7 days.' % a['over_7_days_at_least_pct'])
    p('- The reports count %s deaths; %s of them were in outbreaks listed as reported late.' % (n(a['deaths']), n(a['deaths_in_late'])))
    p('- The Dark Count: about %s outbreaks have probably begun that the public record does not show yet (likely %s to %s). It is an estimate from seventeen years of measured delays.' % (n(c['estimate']), n(c['likely_range'][0]), n(c['likely_range'][1])))
    p('')
    p('By State, whole record (outbreaks | listed late % | at least this % took over 7 days | late median at least, days):')
    for x in sorted(s['by_state'], key=lambda x: -x['outbreaks']):
        p('- %s: %s | %s | %s | %s' % (x['name'], n(x['outbreaks']), x['late_share_pct'], x['over_7_days_at_least_pct'], n(x['late_median_at_least_days'] or 0)))
    p('')
    p('By year (outbreaks | listed late %):')
    p(', '.join('%s: %s | %s' % (x['name'], n(x['outbreaks']), x['late_share_pct']) for x in s['by_year']))
    p('')
    p('By disease, the twelve most common (outbreaks | listed late %):')
    for x in sorted(s['by_disease'], key=lambda x: -x['outbreaks'])[:12]:
        p('- %s: %s | %s' % (x['name'], n(x['outbreaks']), x['late_share_pct']))
    p('')

    p('## Why this matters, in one paragraph')
    p('A 2025 paper in The Lancet Regional Health - Southeast Asia (Kaviprawin, Raju, Sakthivel, Ramalingam; https://doi.org/10.1016/j.lansea.2025.100601) studied these same reports for 2018 to 2023 and wrote that the missing dates "prevented us from calculating the median reporting delay". Lag Phase measures what can be measured for every report since 2009, says plainly what is a floor, and then builds a second record from the news to see what the public record is missing and where its counts were never updated.\n')

    p('## How it was checked')
    sc, ey = t.get('sources_checked_by_code') or {}, t.get('sources_read_by_eye') or {}
    p('- Every press outbreak the code did not find was searched for a second way, on every page of the year\'s reports, and the pages were read.')
    if sc:
        p('- Plain code opened every news page again: %s of %s English pages name the place the entry names; %s of %s pages carry the count the entry gives.'
          % (n(sc['in_english_and_names_the_place']), n(sc['in_english_and_opened']), n(sc['count_found_on_the_page']), n(sc['opened_with_a_count_to_look_for'])))
    if ey:
        p('- The %s entries that check left open were opened and read one by one by an AI model: %s carry the count, %s were corrected to what the page prints, %s page refuses automatic readers.'
          % (n(ey['entries_read']), n(ey['findings'].get('the count is on the page', 0)), n(ey['findings'].get('the entry is corrected to what the page prints', 0)), n(ey['findings'].get('the page refuses automatic readers', 0))))
    p('- All the numbers are rebuilt by code from the raw rows; %s automatic tests pass. The method, the checks and the limits are on method.html.\n' % s['receipts']['tests']['run'])

    p('## Pages of the site')
    p('- index.html: the story. two-records.html: every press outbreak beside the government record. fix.html: what to fix, State by State. map.html: the map. app.html: look up a district. table.html: States, districts and diseases ranked. method.html: how it was read and checked. data/lag-phase-outbreaks.csv and data/lag-phase-fix-list.csv: downloads.')
    text = '\n'.join(out) + '\n'
    open(os.path.join(SITE, 'brief.md'), 'w').write(text)
    print('brief.md written:', len(text), 'characters,', len(out), 'lines')


if __name__ == '__main__':
    main()
