#!/usr/bin/env python3
"""Press against record: did outbreaks the press reported with deaths reach the national weekly record?

Input: data/press_outbreaks.json, a list of outbreaks reported with deaths by newspapers, journals or
official statements. The list was compiled by an AI model searching the web WITHOUT sight of the weekly
reports, and each entry carries the link it came from. This tool does the comparison in plain code:

  found                the record has an outbreak of the same kind of disease, in that district, in that span
  under another name   no such row, but the record has an outbreak of a related kind (diarrhoea filed as food
                       poisoning, encephalitis filed as fever) that began in that district in the same weeks
  not found            neither. The text of every report in the span is then searched for every spelling of
                       the district's name, to show which pages mention the district at all

It also compares the deaths on record with the deaths reported, and the day the press first reported
with the week the outbreak reached the record.

A press count can be wrong and a state's own files may hold what the national weekly report does not.
The claim is only about the public weekly record.

    python3 tools/press_check.py
"""
import csv
import datetime as dt
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
SITE = os.path.join(HERE, '..', 'site', 'data')
PDFS = os.environ.get('LAG_PHASE_PDFS', os.path.join(HERE, '..', '..', 'cache', 'idsp_pdfs'))

BEFORE, AFTER = 60, 240        # a record row counts if it began up to 60 days before the first press report
BEGAN_AFTER = 45               # or up to 45 days after it, and was listed within 240 days
NEAR = (28, 21)                # "same weeks" for a row filed under a related name: began 28 days before to 21 after
RELATED = {                    # kinds of disease an outbreak could plausibly have been filed under instead
    'cholera_diarrhoea': ['Food poisoning'],
    'food_poisoning': ['Acute diarrhoeal disease', 'Cholera'],
    'encephalitis': ['Fever, cause not established', 'Not stated'],
    'dengue': ['Fever, cause not established'],
    'malaria': ['Fever, cause not established'],
    'leptospirosis': ['Fever, cause not established'],
    'scrub_typhus': ['Fever, cause not established'],
    'measles': [],
    'fever_unknown': ['Dengue', 'Malaria', 'Leptospirosis', 'Scrub typhus', 'Acute encephalitis syndrome', 'Japanese encephalitis'],
}
FAMILY = {                     # disease groups in the record that count as "the same kind"
    'cholera_diarrhoea': ['Cholera', 'Acute diarrhoeal disease'],
    'food_poisoning': ['Food poisoning', 'Poisoning, other'],
    'encephalitis': ['Japanese encephalitis', 'Acute encephalitis syndrome'],
    'measles': ['Measles', 'Fever with rash', 'Rubella'],
    'dengue': ['Dengue'],
    'malaria': ['Malaria'],
    'hepatitis': ['Hepatitis A or E, jaundice'],
    'leptospirosis': ['Leptospirosis'],
    'scrub_typhus': ['Scrub typhus'],
    'diphtheria': ['Diphtheria'],
    'nipah': ['Nipah'],
    'kfd': ['Kyasanur forest disease'],
    'fever_unknown': ['Fever, cause not established', 'Not stated', 'Other'],
}


def norm(name):
    return re.sub(r'[^a-z]', '', (name or '').lower())


def names_of(item):
    out = {norm(item['district'])} | {norm(n) for n in item.get('district_other_names') or []}
    return {n for n in out if len(n) >= 4}


def as_date(text):
    text = (text or '').strip()
    for fmt, size in (('%Y-%m-%d', 10), ('%Y-%m', 7)):
        try:
            return dt.datetime.strptime(text[:size], fmt).date()
        except ValueError:
            pass
    return None


def load_rows():
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(DATA, 'outbreaks.csv')) as fh:
        return [r for r in csv.DictReader(fh) if r['start_date'] and r['week_start']]


def in_span(row, anchor, began=None):
    """Began from 60 days before the first press report (or 30 days before the date the press says it
    began, if that is earlier) to 45 days after the report, and listed within 240 days of the report."""
    start = dt.date.fromisoformat(row['start_date'])
    listed = dt.date.fromisoformat(row['week_start'])
    first = anchor - dt.timedelta(days=BEFORE)
    if began:
        first = min(first, began - dt.timedelta(days=30))
    return first <= start <= anchor + dt.timedelta(days=BEGAN_AFTER) and listed <= anchor + dt.timedelta(days=AFTER)


def canonical(places, state, item):
    """The district's name as the map table spells it, or None."""
    for name in [item['district']] + list(item.get('district_other_names') or []):
        found = places.find(state, name)
        if found[3] in ('exact', 'close'):
            return found[0]
    return None


def search_reports(names, anchor, first=None, cache={}):
    """Reports in the span whose text names the district. Returns (reports searched, [(file, page)])."""
    hits, searched = [], 0
    try:
        import pymupdf
    except ImportError:
        return None, []
    reports = json.load(open(os.path.join(DATA, 'reports.json')))
    for e in reports:
        y, w, f = int(e['year']), int(e['week']), e.get('file')
        if not f:
            continue
        monday = dt.date.fromisocalendar(y, min(w, 52), 1) + dt.timedelta(days=7 * max(0, w - 52))
        if not ((first or anchor) - dt.timedelta(days=BEFORE) <= monday <= anchor + dt.timedelta(days=AFTER)):
            continue
        path = os.path.join(PDFS, f)
        if not os.path.exists(path):
            continue
        if f not in cache:
            try:
                cache[f] = [norm(p.get_text()) for p in pymupdf.open(path)]
            except Exception:
                cache[f] = []
        searched += 1
        for i, page in enumerate(cache[f]):
            if any(n in page for n in names):
                hits.append({'report': f, 'page': i + 1})
    return searched, hits


def brief(row):
    return {'uid': row['uid'], 'year': int(row['year']), 'week': int(row['week']), 'district': row['district_matched'] or row['district'],
            'disease': row['disease'], 'cases': row['cases'], 'deaths': row['deaths'], 'start_date': row['start_date'],
            'report_date': row['report_date'], 'week_start': row['week_start'], 'kind': row['kind'],
            'delay_days': row['delay_days'], 'delay_min_days': row['delay_min_days'], 'source': row['source'], 'page': row['page'],
            'left_out_because': row['left_out_because']}


def number(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def check(item, rows, places, spellings):
    if item.get('left_out_because'):
        return dict(item, verdict='left out')
    anchor = as_date(item.get('first_press_date')) or as_date(item.get('began')) or as_date(item.get('peak_date'))
    if not anchor:
        return dict(item, verdict='no usable date')
    names = names_of(item)
    state = norm(item['state'])
    canon = canonical(places, item['state'], item)
    if canon:
        names |= spellings.get((state, canon), set()) | {norm(canon)}
    began = as_date(item.get('began'))
    here = [r for r in rows if in_span(r, anchor, began) and norm(r['state']) == state
            and ((canon and r['district_matched'] == canon) or norm(r['district']) in names)]
    same = [r for r in here if r['disease_group'] in FAMILY.get(item['disease_family'], [])]
    near = [r for r in here if r not in same and r['disease_group'] in RELATED.get(item['disease_family'], [])
            and anchor - dt.timedelta(days=NEAR[0]) <= dt.date.fromisoformat(r['start_date']) <= anchor + dt.timedelta(days=NEAR[1])]
    out = dict(item)
    out['district_in_the_record_as'] = canon
    out['record_rows_same_kind'] = [brief(r) for r in same]
    out['record_rows_related_kind_same_weeks'] = [brief(r) for r in near]
    out['record_rows_other_kinds'] = [brief(r) for r in here if r not in same and r not in near]
    out['record_deaths_same_kind'] = sum(number(r['deaths']) for r in same)
    out['record_cases_same_kind'] = sum(number(r['cases']) for r in same)
    out['record_deaths_any_kind'] = sum(number(r['deaths']) for r in here)
    press_deaths = number(item.get('deaths_reported'))
    if same:
        out['verdict'] = 'found'
        first_listed = min(dt.date.fromisoformat(r['week_start']) for r in same)
        press = as_date(item.get('first_press_date'))
        if press and len(item.get('first_press_date', '')) >= 10:
            # the week's report could not exist before the week ended: compare with its last day
            out['press_days_before_the_record_week_ended'] = (first_listed + dt.timedelta(days=6) - press).days
        out['deaths_on_record_vs_reported'] = [out['record_deaths_same_kind'], press_deaths]
    elif near:
        out['verdict'] = 'under another name'
        out['deaths_on_record_vs_reported'] = [sum(number(r['deaths']) for r in near), press_deaths]
        out['cases_on_record'] = sum(number(r['cases']) for r in near)
    else:
        out['verdict'] = 'not found'
        searched, hits = search_reports(names, anchor, min(anchor, began) if began else anchor)
        out['reports_searched_for_the_name'] = searched
        out['reports_naming_the_district'] = hits
        out['deaths_on_record_vs_reported'] = [0, press_deaths]
    return out


def main():
    items = json.load(open(os.path.join(DATA, 'press_outbreaks.json')))['outbreaks']
    rows = load_rows()
    import build_data as bd
    places = bd.Places()
    spellings = {}
    for r in rows:
        if r['district_matched'] and r['match'] in ('exact', 'close'):
            spellings.setdefault((norm(r['state']), r['district_matched']), set()).add(norm(r['district']))
    spellings = {k: {n for n in v if len(n) >= 5} for k, v in spellings.items()}
    checked = [check(i, rows, places, spellings) for i in items]
    left_out = [c for c in checked if c['verdict'] in ('left out', 'no usable date')]
    usable = [c for c in checked if c['verdict'] not in ('left out', 'no usable date')]
    count = lambda v: sum(c['verdict'] == v for c in usable)
    found = [c for c in usable if c['verdict'] == 'found']
    fewer = [c for c in found if c['deaths_on_record_vs_reported'][0] < 0.5 * c['deaths_on_record_vs_reported'][1]]
    none = [c for c in found if c['deaths_on_record_vs_reported'][0] == 0]
    press_first = [c['press_days_before_the_record_week_ended'] for c in found if c.get('press_days_before_the_record_week_ended', -1) > 0]
    out = {
        'about': 'Outbreaks reported with deaths by the press, journals or official statements, checked against the '
                 'national weekly outbreak record. The list was compiled by an AI model searching the web without '
                 'sight of the weekly reports; the comparison is plain code. It is a chosen list of well-documented '
                 'outbreaks, not a random sample, so the shares describe this list only.',
        'made_on': dt.date.today().isoformat(),
        'outbreaks_checked': len(usable),
        'found_same_kind': count('found'),
        'under_another_name': count('under another name'),
        'not_found': count('not found'),
        'found_with_under_half_the_reported_deaths': len(fewer),
        'found_with_no_deaths_on_record': len(none),
        'deaths_reported_in_all': sum(number(c.get('deaths_reported')) for c in usable),
        'deaths_on_record_in_all': sum(c['deaths_on_record_vs_reported'][0] for c in usable),
        'press_was_first_in': len(press_first),
        'span_days': [BEFORE, BEGAN_AFTER, AFTER],
        'left_out': [{'state': c['state'], 'district': c['district'], 'disease': c['disease'], 'why': c.get('left_out_because') or 'no usable date'} for c in left_out],
        'outbreaks': sorted(usable, key=lambda c: (c['verdict'] == 'found', -number(c.get('deaths_reported')))),
    }
    for folder in (DATA, SITE):
        with open(os.path.join(folder, 'press_check.json'), 'w') as fh:
            json.dump(out, fh, separators=(',', ':'))
    print({k: v for k, v in out.items() if k not in ('outbreaks', 'about')})
    for c in out['outbreaks']:
        print('%-18s %-14s %-22s %s  reported deaths %s, on record %s' % (
            c['verdict'], c['state'][:14], c['district'][:22], (c.get('first_press_date') or '')[:10],
            c.get('deaths_reported'), c['deaths_on_record_vs_reported'][0]))


if __name__ == '__main__':
    main()
