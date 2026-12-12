"""Score the by-eye accuracy check.

Reads data/check_sample.csv after the seen_* columns have been filled in from the original report
pages, and prints how often the reader agreed with the page, field by field, plus every row that
did not match.

How the seen_* columns are filled:
    seen_start, seen_report   the date as printed on the page, written YYYY-MM-DD (also accepts
                              DD-MM-YYYY, DD/MM/YYYY, DD.MM.YYYY and two-digit years);
                              "none" if the page prints no such date; "month" plus a note if the
                              page prints only a month
    seen_district_ok, seen_disease_ok, seen_cases_ok, seen_deaths_ok    y or n
Rows with nothing filled in are counted as not checked and left out of the rates.

Usage:  python3 tools/score_check.py            prints a summary
        python3 tools/score_check.py --json     also writes data/check_result.json
"""
import csv
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUND = int(os.environ.get('LAG_PHASE_CHECK_ROUND', '1'))
SUFFIX = '' if ROUND == 1 else '_round%d' % ROUND
YN = ['seen_state_ok', 'seen_district_ok', 'seen_disease_ok', 'seen_cases_ok', 'seen_deaths_ok']
NAMES = {'start': 'start date', 'report': 'reporting date', 'seen_state_ok': 'state', 'seen_district_ok': 'district',
         'seen_disease_ok': 'disease', 'seen_cases_ok': 'cases', 'seen_deaths_ok': 'deaths'}


def norm_date(text):
    """Return YYYY-MM-DD, '' for none, or the text itself in lower case if it is not a full date."""
    t = (text or '').strip().lower()
    if t in ('', 'none', '-', 'na', 'n/a'):
        return ''
    m = re.fullmatch(r'(\d{4})-(\d{1,2})-(\d{1,2})', t)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.fullmatch(r'(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})', t)
        if not m:
            return t
        d, mo, y = map(int, m.groups())
        if y < 100:
            y += 2000
    try:
        return datetime.date(y, mo, d).isoformat()
    except ValueError:
        return t


def main(write_json=False):
    path = os.path.join(ROOT, 'data', 'check_sample%s.csv' % SUFFIX)
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        r.setdefault('seen_state_ok', '')
    checked = [r for r in rows if any((r[k] or '').strip() for k in ['seen_start', 'seen_report'] + YN)]
    tally = {k: [0, 0] for k in ['start', 'report'] + YN}             # field: [matched, checked]
    wrong = []
    rows_all_ok = 0
    for r in checked:
        bad = []
        for field, seen, got in (('start', r['seen_start'], r['start_date']), ('report', r['seen_report'], r['report_date'])):
            if not (seen or '').strip():
                continue
            tally[field][1] += 1
            if norm_date(seen) == norm_date(got):
                tally[field][0] += 1
            else:
                bad.append('%s: page %s, reader %s' % (NAMES[field], seen.strip(), got or 'none'))
        for k in YN:
            v = (r[k] or '').strip().lower()
            if v not in ('y', 'n'):
                continue
            tally[k][1] += 1
            if v == 'y':
                tally[k][0] += 1
            else:
                bad.append(NAMES[k])
        if bad:
            wrong.append({'source': r['source'], 'page': r['page'], 'state': r['state'], 'district': r['district'],
                          'disease': r['disease'], 'kind': r['kind'], 'problems': bad, 'note': r['note']})
        else:
            rows_all_ok += 1

    print('%d rows sampled, %d checked against the original page' % (len(rows), len(checked)))
    if not checked:
        return
    print('%d of %d rows matched the page in every field checked (%.1f%%)'
          % (rows_all_ok, len(checked), 100.0 * rows_all_ok / len(checked)))
    for k in ['start', 'report'] + YN:
        ok, n = tally[k]
        if n:
            print('  %-15s %d of %d match (%.1f%%)' % (NAMES[k], ok, n, 100.0 * ok / n))
    by_kind = {}
    for r in checked:
        by_kind[r['kind']] = by_kind.get(r['kind'], 0) + 1
    print('  by kind:', ', '.join('%s %d' % kv for kv in sorted(by_kind.items())))
    if wrong:
        print('Rows that did not match:')
        for w in wrong:
            print('  %s page %s, %s, %s, %s (%s): %s%s' % (w['source'], w['page'], w['state'], w['district'], w['disease'],
                                                         w['kind'], '; '.join(w['problems']),
                                                         ' [' + w['note'] + ']' if w['note'] else ''))
    if write_json:
        out = os.path.join(ROOT, 'data', 'check_result%s.json' % SUFFIX)
        by_path = os.path.join(ROOT, 'data', 'check_by%s.json' % SUFFIX)
        who = json.load(open(by_path)).get('checked_by', '') if os.path.exists(by_path) else ''
        json.dump({'checked_by': who, 'sampled': len(rows), 'checked': len(checked), 'rows_all_ok': rows_all_ok,
                   'fields': {NAMES[k]: {'match': tally[k][0], 'checked': tally[k][1]} for k in tally},
                   'by_kind': by_kind, 'not_matched': wrong}, open(out, 'w'), indent=1)
        print('written', out)


if __name__ == '__main__':
    main('--json' in sys.argv)
