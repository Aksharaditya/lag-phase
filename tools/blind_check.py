"""A second, independent reading of the sampled rows, done blind.

tools/sample_for_check.py draws the sample (data/check_sample.csv). This tool turns it into question sheets
that do NOT show what the reader got for the dates, the cases or the deaths. A second reader (a person, or
an AI model looking at the picture of the page, which is a different route from the reader's table finder)
opens each page, finds the row, and writes down what is printed. `merge` then puts those answers into the
seen_* columns, and tools/score_check.py prints how often the two readings agree.

Usage:
    python3 tools/blind_check.py make <out_dir> [rows_per_sheet]     write sheet_1.json, sheet_2.json, ...
    python3 tools/blind_check.py merge <answers_dir> "<who did the second reading>"

A sheet is a list of questions: {n, pdf, page, section, row_on_page, state, district, disease}.
An answer file (answers_*.json) is a list of:
    {n, found: true/false, start: "YYYY-MM-DD" | "none" | text as printed, report: same,
     cases: "23", deaths: "0", district_ok: "y"/"n", disease_ok: "y"/"n", note: ""}
"""
import collections
import csv
import datetime as dt
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUND = int(os.environ.get('LAG_PHASE_CHECK_ROUND', '1'))
SUFFIX = '' if ROUND == 1 else '_round%d' % ROUND
SAMPLE = os.path.join(ROOT, 'data', 'check_sample%s.csv' % SUFFIX)
OLD_NAMES = {'orissa': 'odisha', 'uttaranchal': 'uttarakhand', 'pondicherry': 'puducherry', 'kerela': 'kerala',
             'nctofdelhi': 'delhi', 'newdelhi': 'delhi', 'jammukashmir': 'jammuandkashmir',
             'dadranagarhaveli': 'dadraandnagarhavelianddamananddiu', 'dadraandnagarhaveli': 'dadraandnagarhavelianddamananddiu',
             'damananddiu': 'dadraandnagarhavelianddamananddiu', 'damandiu': 'dadraandnagarhavelianddamananddiu',
             'andamannicobar': 'andamanandnicobarislands', 'andamanandnicobar': 'andamanandnicobarislands',
             'andamannicobarislands': 'andamanandnicobarislands', 'chattisgarh': 'chhattisgarh', 'chhatisgarh': 'chhattisgarh',
             'tamilnadu': 'tamilnadu', 'uttrakhand': 'uttarakhand', 'telengana': 'telangana'}


def same_state(seen, got):
    k = lambda t: re.sub(r'[^a-z]', '', (t or '').lower().replace('&amp;', 'and').replace('&', 'and'))
    a, b = k(seen), k(got)
    a, b = OLD_NAMES.get(a, a), OLD_NAMES.get(b, b)
    return bool(a) and a == b


def merge_states(answers_dir):
    """Put a separate blind reading of the state (answers_*.json: [{n, found, state, ...}]) into seen_state_ok."""
    answers = {}
    for path in sorted(glob.glob(os.path.join(answers_dir, 'answers_*.json'))):
        for a in json.load(open(path)):
            answers[int(a['n'])] = a
    rows = list(csv.DictReader(open(SAMPLE)))
    fields = list(rows[0].keys())
    if 'seen_state_ok' not in fields:
        fields.insert(fields.index('seen_district_ok'), 'seen_state_ok')
    done = 0
    for n, r in enumerate(rows, 1):
        a = answers.get(n)
        r.setdefault('seen_state_ok', '')
        if not a or not a.get('found', True):
            continue
        done += 1
        ok = same_state(a.get('state'), r['state'])
        r['seen_state_ok'] = 'y' if ok else 'n'
        if not ok:
            r['note'] = ('page state %s, reader %s. ' % (a.get('state'), r['state'] or 'blank') + (r.get('note') or '')).strip()
    with open(SAMPLE, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(done, 'of', len(rows), 'rows now have a blind reading of the state')


def position_on_page():
    """For every row of the cleaned table: its place among the rows read from the same page (1 = first)."""
    seen, place = collections.Counter(), {}
    with open(os.path.join(ROOT, 'data', 'outbreaks.csv')) as fh:
        for r in csv.DictReader(fh):
            k = (r['source'], r['page'])
            seen[k] += 1
            place[(r['source'], r['page'], r['district'], r['disease'], r['start_date'], r['cases'])] = seen[k]
    return place


def make(out_dir, per_sheet=36):
    os.makedirs(out_dir, exist_ok=True)
    place = position_on_page()
    rows = list(csv.DictReader(open(SAMPLE)))
    sheets = [rows[i:i + per_sheet] for i in range(0, len(rows), per_sheet)]
    n = 0
    for s, part in enumerate(sheets, 1):
        qs = []
        for r in part:
            n += 1
            q = {'n': n, 'pdf': r['source'], 'page': int(r['page']),
                 'section': 'reported late list' if r['kind'] == 'late' or 'late' in r.get('flags', '') else '',
                 'row_on_page': place.get((r['source'], r['page'], r['district'], r['disease'], r['start_date'], r['cases'])),
                 'district': r['district'], 'disease': r['disease']}
            if ROUND == 1:
                q['state'] = r['state']                     # round 1 showed the state; it was then read blind separately
            qs.append(q)
        json.dump(qs, open(os.path.join(out_dir, f'sheet_{s}.json'), 'w'), indent=1)
    print(len(rows), 'questions in', len(sheets), 'sheets written to', out_dir)


def as_date(text, reader_value):
    """What the second reader wrote, as YYYY-MM-DD where possible. A spreadsheet serial number printed on the
    page (some 2026 reports) is turned into its date; day and month are swapped if that is what the reader's
    documented repair does and the swapped date is the reader's."""
    t = (text or '').strip()
    if t.lower() in ('', 'none', 'na', 'n/a', '-'):
        return 'none'
    if re.fullmatch(r'[34]\d{4}', t):
        d = dt.date(1899, 12, 30) + dt.timedelta(days=int(t))
        if d.isoformat() != reader_value and d.day <= 12:
            try:
                swapped = dt.date(d.year, d.day, d.month).isoformat()
                if swapped == reader_value:
                    return swapped
            except ValueError:
                pass
        return d.isoformat()
    return t


def num(text):
    t = re.sub(r'\D', '', text or '')
    return str(int(t)) if t else ''


def merge(answers_dir, who):
    answers = {}
    for path in sorted(glob.glob(os.path.join(answers_dir, 'answers_*.json'))):
        for a in json.load(open(path)):
            answers[int(a['n'])] = a
    rows = list(csv.DictReader(open(SAMPLE)))
    fields = list(rows[0].keys())
    filled = 0
    for n, r in enumerate(rows, 1):
        a = answers.get(n)
        if not a:
            continue
        filled += 1
        if not a.get('found', True):
            r['note'] = ('row not found on the page by the second reader. ' + (a.get('note') or '')).strip()
            for k in ('seen_district_ok', 'seen_disease_ok'):
                r[k] = 'n'
            continue
        r['seen_start'] = as_date(a.get('start'), r['start_date'])
        r['seen_report'] = as_date(a.get('report'), r['report_date'])
        if 'state' in a and 'seen_state_ok' in r:
            ok = same_state(a.get('state'), r['state'])
            r['seen_state_ok'] = 'y' if ok else 'n'
            if not ok:
                a['note'] = ('page state %s, reader %s. ' % (a.get('state'), r['state'] or 'blank') + (a.get('note') or '')).strip()
        r['seen_district_ok'] = (a.get('district_ok') or '').strip().lower()[:1]
        r['seen_disease_ok'] = (a.get('disease_ok') or '').strip().lower()[:1]
        r['seen_cases_ok'] = 'y' if num(a.get('cases')) == num(r['cases']) else 'n'
        r['seen_deaths_ok'] = 'y' if num(a.get('deaths')) == num(r['deaths']) else 'n'
        note = (a.get('note') or '').strip()
        if r['seen_cases_ok'] == 'n':
            note = ('page cases %s, reader %s. ' % (a.get('cases'), r['cases'] or 'blank') + note).strip()
        if r['seen_deaths_ok'] == 'n':
            note = ('page deaths %s, reader %s. ' % (a.get('deaths'), r['deaths'] or 'blank') + note).strip()
        r['note'] = note
    with open(SAMPLE, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    json.dump({'checked_by': who, 'answers': filled}, open(os.path.join(ROOT, 'data', 'check_by%s.json' % SUFFIX), 'w'))
    print(filled, 'of', len(rows), 'sampled rows now have a second reading, by:', who)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'make':
        make(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 36)
    elif len(sys.argv) >= 4 and sys.argv[1] == 'merge':
        merge(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 3 and sys.argv[1] == 'merge-states':
        merge_states(sys.argv[2])
    else:
        print(__doc__)
