#!/usr/bin/env python3
"""Write the "What it found" block of README.md from the site's data files.

No number in the README is typed by hand: this prints each one from site/data/ and replaces the text
between the two markers. Run it after any rebuild.

    python3 tools/readme_findings.py            # rewrites the block
    python3 tools/readme_findings.py --check    # exits 1 if the block is not what the data gives
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
START, END = '<!-- findings:start -->', '<!-- findings:end -->'
n = lambda x: '{:,}'.format(int(round(x)))


def day(iso):
    d = dt.date.fromisoformat(iso)
    return '%d %s %d' % (d.day, d.strftime('%B'), d.year)


def block():
    load = lambda name: json.load(open(os.path.join(ROOT, 'site', 'data', name)))
    s, t, c = load('summary.json'), load('two_records.json'), load('nowcast.json')
    a, f, d = s['all'], t['who_had_it_first'], t['deaths']
    langs = len([k for k in t['source_languages'] if k != 'not stated'])
    lines = [
        '**The two records of %d.**' % t['year'],
        '',
        '- The press record holds %s local outbreaks, read from the news in %d languages; %s come from news not in English.'
        % (n(t['press_record_outbreaks']), langs, n(t['from_sources_not_in_english'])),
        '- Of %s from weeks the government record already covers, %s are in it and **%s are not in the public weekly record**.'
        % (n(t['could_be_judged']), n(t['in_the_record']), n(t['not_in_the_record'])),
        '- For half of the outbreaks in both records, the news had reported it at least **%s days** before the government\'s weekly report was made.'
        % n(f['press_ahead_of_the_report_days_median']),
        '- The districts usually told the programme as early as the press did: before the news in %s, the same day in %s, after it in %s. What comes late is the public record.'
        % (n(f['reported_to_the_programme_before_the_press']), n(f['same_day']), n(f['press_before_the_reporting_date'])),
        '- In %s outbreaks in both records where the press reported deaths: %s deaths in the news (%s counting only what officials confirmed), %s in the government\'s rows. A press count can be wrong; the site shows both.'
        % (n(d['outbreaks_with_press_deaths']), n(d['press']), n(d['press_counting_only_what_officials_confirmed']), n(d['record'])),
        '- The government\'s public record ends on %s. The press record has %s outbreaks since then, with %s people reported ill.'
        % (day(t['record_ends']), n(t['after_the_record_ends']), n(t['cases_reported_after_the_record_ends'])),
        '',
        '**The government record on its own, 2009 to %d.**' % t['year'],
        '',
        '- %s weekly reports read, %s outbreaks.' % (n(s['reports_read']), n(a['outbreaks'])),
        '- Three in four outbreaks carry both dates: half were reported within %s day.' % n(a['on_time_median_days']),
        '- %s%% are listed as "reported late" with no reporting date: half of those took **at least %s days**.'
        % (a['late_share_pct'], n(a['late_median_at_least_days'])),
        '- Those late-listed outbreaks hold %s of the %s deaths on record.' % (n(a['deaths_in_late']), n(a['deaths'])),
        '- The Dark Count: about %s outbreaks have probably begun that the public record does not show yet (likely %s to %s).'
        % (n(c['estimate']), n(c['likely_range'][0]), n(c['likely_range'][1])),
        '',
        'Printed from `site/data/` by `tools/readme_findings.py`. The press record is what six AI readers found in the news, not every story printed, and "not in the record" means the public weekly outbreak record: a State\'s own files may hold the outbreak.',
    ]
    return '\n'.join(lines)


def main():
    path = os.path.join(ROOT, 'README.md')
    text = open(path).read()
    head, rest = text.split(START)
    old, tail = rest.split(END)
    new = '\n' + block() + '\n'
    if '--check' in sys.argv:
        if old != new:
            print('README.md: the "What it found" block is not what the data gives. Run tools/readme_findings.py')
            sys.exit(1)
        print('README findings block matches the data')
        return
    open(path, 'w').write(head + START + new + END + tail)
    print('README.md findings block written')


if __name__ == '__main__':
    main()
