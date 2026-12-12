#!/usr/bin/env python3
"""Read the week each report says it covers, from the line printed at the top of its first page.

The week number on the government list is not always the calendar week the report covers: the 2010
reports are numbered one week ahead ("37th week (ending 12th September) 2010"). The printed line is the
report's own statement, so it wins. Writes data/report_weeks.json: {file: last day of the week}.

    python3 tools/read_week_headers.py            # reads only reports not yet in the file
"""
import datetime as dt
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
PDFS = os.environ.get('LAG_PHASE_PDFS', os.path.join(HERE, '..', '..', 'cache', 'idsp_pdfs'))
OUT = os.path.join(DATA, 'report_weeks.json')

MONTHS = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
DAY_MONTH = r'(\d{1,2})\s*(?:st|nd|rd|th)?\s*,?\s*([A-Za-z]{3,9})'
ENDING = re.compile(r'ending\s+' + DAY_MONTH, re.I)
RANGE_END = re.compile(r'(?:\bto\b|-|–)\s*' + DAY_MONTH, re.I)


def listed_week_end(year, week):
    """Sunday of the numbered week, counted the way the rest of the tools count it."""
    if week <= 52:
        monday = dt.date.fromisocalendar(year, week, 1)
    else:
        monday = dt.date.fromisocalendar(year, 52, 1) + dt.timedelta(days=7 * (week - 52))
    return monday + dt.timedelta(days=6)


def printed_week_end(text, year, week):
    """The last day of the week printed in the heading, or None when no usable date is printed.

    Only a Sunday within three weeks of the numbered week is accepted; anything else is treated as a
    misprint and the numbered week stands."""
    listed = listed_week_end(year, week)
    head = ' '.join(text.split())[:1500]
    for pattern in (ENDING, RANGE_END):
        for m in pattern.finditer(head):
            month = MONTHS.get(m.group(2)[:3].lower())
            if not month:
                continue
            best = None
            for y in (year - 1, year, year + 1):
                try:
                    day = dt.date(y, month, int(m.group(1)))
                except ValueError:
                    continue
                if best is None or abs((day - listed).days) < abs((best - listed).days):
                    best = day
            if best and best.weekday() == 6 and abs((best - listed).days) <= 21:
                return best
    return None


def main():
    import pymupdf
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    reports = json.load(open(os.path.join(DATA, 'reports.json')))
    for e in reports:
        f = e.get('file')
        path = os.path.join(PDFS, f) if f else None
        if not f or f in done or not os.path.exists(path):
            continue
        try:
            doc = pymupdf.open(path)
            text = doc[0].get_text() + (doc[1].get_text() if len(doc) > 1 and len(doc[0].get_text()) < 200 else '')
        except Exception as err:          # a damaged file: the numbered week stands
            print('could not open', f, err, file=sys.stderr)
            continue
        end = printed_week_end(text, int(e['year']), int(e['week']))
        done[f] = end.isoformat() if end else ''
    with open(OUT, 'w') as fh:
        json.dump(dict(sorted(done.items())), fh, indent=0)
    printed = [f for f, d in done.items() if d]
    print('%d reports, %d with a printed week' % (len(done), len(printed)))


if __name__ == '__main__':
    main()
