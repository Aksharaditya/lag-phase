#!/usr/bin/env python3
"""Read, from the first page of every weekly report, how many States and Union Territories sent in an
outbreak report that week, and how many of those sent a "NIL" report (nothing to report).

The reports print this under "Reporting Status of States/UTs". A number is kept only when it is printed
as text and is believable (0 to 37 States and UTs; NIL not above the number that reported). Reports that
show the figures only in a picture, or not at all, are left blank and counted as such.

Writes data/reporting_status.json: {file: {"reported": n, "nil": n}}.

    python3 tools/read_reporting_status.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
PDFS = os.environ.get('LAG_PHASE_PDFS', os.path.join(HERE, '..', '..', 'cache', 'idsp_pdfs'))
OUT = os.path.join(DATA, 'reporting_status.json')

REPORTED = re.compile(r'submitted\s+outbreak\s+report\s*\(\s*including\s+NIL\s+report\s*\)\s*(\d{1,2})\b', re.I)
NIL = re.compile(r'submitted\s+.NIL.\s+outbreak\s+report\s*(\d{1,2})\b', re.I)


def status(text):
    """(reported, nil) as printed, or None for a figure that is missing or not believable."""
    flat = ' '.join(text.split())
    a, b = REPORTED.search(flat), NIL.search(flat)
    reported = int(a.group(1)) if a else None
    nil = int(b.group(1)) if b else None
    if reported is not None and not 1 <= reported <= 37:
        reported = None
    if nil is not None and (nil > 37 or (reported is not None and nil > reported)):
        nil = None
    return reported, nil


def main():
    import pymupdf
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for e in json.load(open(os.path.join(DATA, 'reports.json'))):
        f = e.get('file')
        path = os.path.join(PDFS, f) if f else None
        if not f or f in done or not os.path.exists(path):
            continue
        try:
            doc = pymupdf.open(path)
            text = doc[0].get_text() + (' ' + doc[1].get_text() if len(doc) > 1 else '')
        except Exception as err:
            print('could not open', f, err, file=sys.stderr)
            continue
        reported, nil = status(text)
        done[f] = {'reported': reported, 'nil': nil}
    with open(OUT, 'w') as fh:
        json.dump(dict(sorted(done.items())), fh, indent=0)
    have = [v for v in done.values() if v['reported'] is not None]
    print('%d reports, %d with the number of States and UTs that reported' % (len(done), len(have)))


if __name__ == '__main__':
    main()
