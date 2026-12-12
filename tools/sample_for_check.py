"""Draw a fair sample of outbreak rows to check by eye against the original report pages.

The sample is random but repeatable (fixed seed), and spread evenly over the years so that every
layout of the report is tested, not only the years with the most outbreaks.

Output: data/check_sample.csv, one row per sampled outbreak, with what the reader got and empty
columns for what a person sees on the page:
    seen_start, seen_report   the dates as printed on the page (blank if the page prints none)
    seen_district_ok, seen_disease_ok, seen_cases_ok, seen_deaths_ok    y or n
    note
tools/score_check.py then compares the two and prints the error rate.

Usage:  python3 tools/sample_for_check.py [rows_per_year]      (default 8)
"""
import collections
import csv
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261212
# A second round (LAG_PHASE_CHECK_ROUND=2) draws fresh rows with another seed, leaving out every row drawn
# before, and writes data/check_sample_round2.csv. It is used to check the table again after repairs.
ROUND = int(os.environ.get('LAG_PHASE_CHECK_ROUND', '1'))
SUFFIX = '' if ROUND == 1 else '_round%d' % ROUND
IDENT = ('source', 'page', 'district', 'disease', 'start_date', 'cases')


def main(per_year=8):
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'outbreaks.csv'))))
    by_year = collections.defaultdict(list)
    for r in rows:                                          # left-out rows are sampled too: they are part of the reading
        by_year[r['year']].append(r)
    rng = random.Random(SEED + ROUND - 1)
    drawn = set()
    for n in range(1, ROUND):
        earlier = os.path.join(ROOT, 'data', 'check_sample%s.csv' % ('' if n == 1 else '_round%d' % n))
        if os.path.exists(earlier):
            drawn |= {(r['source'], r['page']) for r in csv.DictReader(open(earlier))}
    for year in by_year:                                    # a fresh round takes no row from a page checked before
        by_year[year] = [r for r in by_year[year] if (r['source'], r['page']) not in drawn]
    picked = []
    for year in sorted(by_year):
        pool = sorted(by_year[year], key=lambda r: (r['source'], r['page'], r['district'], r['disease'], r['start_date']))
        picked += rng.sample(pool, min(per_year, len(pool)))
    keep = ['year', 'week', 'source', 'page', 'kind', 'uid', 'state', 'district', 'disease', 'cases', 'deaths',
            'start_date', 'report_date', 'delay_days', 'delay_min_days', 'left_out_because', 'flags']
    extra = ['seen_start', 'seen_report', 'seen_state_ok', 'seen_district_ok', 'seen_disease_ok', 'seen_cases_ok',
             'seen_deaths_ok', 'note']
    out = os.path.join(ROOT, 'data', 'check_sample%s.csv' % SUFFIX)
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keep + extra)
        w.writeheader()
        for r in picked:
            w.writerow({**{k: r[k] for k in keep}, **{k: '' for k in extra}})
    print(len(picked), 'rows from', len(by_year), 'years written to', out)


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
