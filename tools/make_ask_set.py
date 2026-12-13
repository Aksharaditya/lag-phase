#!/usr/bin/env python3
"""Write data/ask_set.csv: questions a reader might ask the "Ask" page, each with the answer the data gives.

Plain code makes every pair from site/data/, so each answer is right by construction. Two uses:
  - a test set: put a model's answers beside these and count how many agree;
  - a training or adaptation set for an assistant that answers about this record (tools/adaption_run.py
    sends it to Adaption's Adaptive Data to be rephrased and graded).

    python3 tools/make_ask_set.py
"""
import csv
import datetime as dt
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, '..', 'site', 'data')
OUT = os.path.join(HERE, '..', 'data', 'ask_set.csv')
load = lambda name: json.load(open(os.path.join(SITE, name)))
n = lambda x: '{:,}'.format(int(round(x)))
LIMIT = '"Not in the record" means the public weekly outbreak record; a State\'s own files may hold it.'


def day(iso):
    d = dt.date.fromisoformat(iso)
    return '%d %s %d' % (d.day, d.strftime('%B'), d.year)


def where(o):
    return '%s, %s district, %s' % (o.get('place') or 'a place not named', o['district'], o['state'])


def main():
    t, s, f = load('two_records.json'), load('summary.json'), load('fix_list.json')
    a, w, d = s['all'], t['who_had_it_first'], t['deaths']
    rows = []
    add = lambda kind, q, ans: rows.append({'kind': kind, 'prompt': q, 'answer': ans})

    # the whole picture
    add('overall', 'How many outbreaks did the news of %d report, and how many are in the government record?' % t['year'],
        'The press record holds %s outbreaks. %s come from weeks the government record covers: %s are in it and %s are not in the public weekly record. %s are too recent to judge and %s were reported after the record ends on %s.'
        % (n(t['press_record_outbreaks']), n(t['could_be_judged']), n(t['in_the_record']), n(t['not_in_the_record']),
           n(t['too_recent_to_judge']), n(t['after_the_record_ends']), day(t['record_ends'])))
    add('overall', 'What does "44 days" mean on this site?'.replace('44', str(w['press_ahead_of_the_report_days_median'])),
        'For half of the outbreaks in both records, the news had reported it at least %s days before the government\'s weekly report was made. It is the halfway mark, not the smallest gap and not the average.'
        % n(w['press_ahead_of_the_report_days_median']))
    add('overall', 'Did the districts know about the outbreaks before the news did?',
        'Usually as early. The district had told the programme before the first news report in %s outbreaks, on the same day in %s, and after it in %s. What comes late is the public record.'
        % (n(w['reported_to_the_programme_before_the_press']), n(w['same_day']), n(w['press_before_the_reporting_date'])))
    add('overall', 'How do the death counts in the news compare with the government record?',
        'In %s outbreaks in both records where the news reported deaths, the news counts %s deaths (%s counting only what officials confirmed) and the government\'s rows print %s. A press count can be wrong.'
        % (n(d['outbreaks_with_press_deaths']), n(d['press']), n(d['press_counting_only_what_officials_confirmed']), n(d['record'])))
    add('overall', 'How many outbreaks took more than 7 days to be reported?',
        'At least %s%% of the %s outbreaks in the reports since 2009. Outbreaks listed as reported late print no reporting date, so the figure is a floor.'
        % (a['over_7_days_at_least_pct'], n(a['outbreaks'])))
    add('overall', 'Is Lag Phase an early-warning system?',
        'No. The weekly reports come out about two months after the events. It shows where the public record is late or thin, so it can be fixed.')
    add('overall', 'What is on the fix list?',
        '%s items in %s States: %s outbreaks in the news to check and add, %s rows where the news reported more deaths than the row prints, %s listed as another disease, and %s reported since the public record ends. Each item is something to check, not a finding.'
        % (n(f['items_in_all']), n(len(f['states'])), n(f['counts']['add']), n(f['counts']['deaths']), n(f['counts']['name']), n(f['counts']['since'])))

    # State by State
    for st in sorted(set(o['state'] for o in t['outbreaks'])):
        mine = [o for o in t['outbreaks'] if o['state'] == st]
        count = lambda v: sum(o['verdict'] == v for o in mine)
        missing = sorted((o for o in mine if o['verdict'] == 'not in the record'), key=lambda o: o['first_press_date'])
        if missing:
            listed = '; '.join('%s (first news report %s, %s)' % (where(o), day(o['first_press_date']), o.get('disease') or 'illness not named') for o in missing)
            ans = '%s: %s. ' % (n(len(missing)), listed)
        else:
            ans = 'None of the press outbreaks from %s that could be judged is missing from the public weekly record. ' % st
        rest = []
        if count('too recent to judge'):
            rest.append('%s too recent to judge' % n(count('too recent to judge')))
        if count('after the record ends'):
            rest.append('%s reported after the record ends' % n(count('after the record ends')))
        if rest:
            ans += 'Separately, ' + ' and '.join(rest) + '; those are not counted as missing. '
        add('state', 'Which outbreaks in %s are not in the public weekly record?' % st, ans + LIMIT)
        add('state', 'How many outbreaks did the news report in %s in %d?' % (st, t['year']),
            '%s: %s in both records, %s listed as another disease, %s not in the public weekly record, %s too recent to judge, %s after the record ends.'
            % (n(len(mine)), n(count('in both')), n(count('under another name')), n(count('not in the record')),
               n(count('too recent to judge')), n(count('after the record ends'))))

    # one outbreak at a time
    for o in sorted(t['outbreaks'], key=lambda o: (o['state'], o['first_press_date'])):
        q = 'Is the outbreak of %s at %s, first in the news on %s, in the government\'s public weekly record?' % (
            (o.get('disease') or 'illness').lower(), where(o), day(o['first_press_date']))
        row = (o.get('record_rows') or [{}])[0]
        v = o['verdict']
        if v in ('in both', 'under another name') and row.get('uid'):
            ans = 'Yes. Government row %s lists it%s: %s cases and %s deaths.' % (
                row['uid'], ' as %s' % row['disease'] if row.get('disease') else '', n(o.get('record_cases') or 0), n(o.get('record_deaths') or 0))
            if o.get('deaths_reported'):
                ans += ' The news reported %s deaths%s.' % (n(o['deaths_reported']), ' (%s confirmed by officials)' % n(o['deaths_official']) if o.get('deaths_official') is not None else '')
        elif v == 'not in the record':
            ans = 'No row of the %d weekly reports lists it. %s' % (t['year'], LIMIT)
        elif v == 'too recent to judge':
            ans = 'It cannot be judged yet: it is too recent, and the record may still list it late.'
        else:
            ans = 'It cannot be judged yet: it was reported after the public record ends on %s.' % day(t['record_ends'])
        add('outbreak', q, ans)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='') as fh:
        wr = csv.DictWriter(fh, fieldnames=['kind', 'prompt', 'answer'])
        wr.writeheader()
        wr.writerows(rows)
    print('ask_set.csv written:', len(rows), 'questions')


if __name__ == '__main__':
    main()
