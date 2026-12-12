#!/usr/bin/env python3
"""The dark count: how many outbreaks have probably begun that the public weekly record does not show yet.

The public record always ends weeks ago, and even the weeks it covers are not complete: some outbreaks
that began in them will only be listed in later reports. From the delays measured in 17 years of reports
this estimates, for any date, how many outbreaks have begun and are not in the record yet.

    expected still unlisted = level x sum over start weeks of  usual(week) x (1 - listed_by(age of week))

    usual(week)      outbreaks that began in the same calendar week of the two years before (3-week mean)
    listed_by(k)     share of outbreaks that are in the record within k report weeks of the week they began
    level            how this year is running against the usual, from weeks old enough to be mostly listed

It is tested by hiding the record after a past week, estimating, and counting what later reports revealed.
Two settings are chosen on cut-offs before 2023; the test from 2023 on is not used to choose anything.

It estimates gaps in the public record. It does not predict disease and it is not an early warning.

    python3 tools/nowcast.py
"""
import collections
import csv
import datetime as dt
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
SITE = os.path.join(HERE, '..', 'site', 'data')

WEEK = dt.timedelta(days=7)
MATURE_FROM, MATURE_TO = 104, 40     # start weeks this many weeks before the cut-off teach the listing curve
LEVEL_LIMITS = (0.4, 2.5)
# Two settings are chosen by trial, on cut-offs before TEST_FROM only (see choose()):
#   years  how many earlier years make up "usual";  level  which weeks before the cut-off show how this
#   year is running (from, to), or None to assume a usual year.
DEFAULT = {'years': (1, 2), 'level': (30, 8)}
CHOICES = [{'years': y, 'level': l} for y in ((1,), (1, 2), (1, 2, 3)) for l in ((30, 8), (20, 6), (16, 4), None)]
LOOK_BACK = 40                       # weeks before the cut-off that can still hold unlisted outbreaks
TRUTH_NEEDS = 30                     # weeks of later reports needed before a past estimate can be scored
TEST_FROM = 2023                     # cut-offs from this year on are the headline test


def monday(day):
    return day - dt.timedelta(days=day.weekday())


def load(path=None):
    """Used outbreaks as (week it began, week it was listed, state)."""
    out = []
    with open(path or os.path.join(DATA, 'outbreaks.csv')) as fh:
        for r in csv.DictReader(fh):
            if r['left_out_because'] or not r['start_date'] or not r['week_start']:
                continue
            began = monday(dt.date.fromisoformat(r['start_date']))
            listed = dt.date.fromisoformat(r['week_start'])
            out.append((min(began, listed), listed, r['state']))
    return out


def listing_curve(known, cut):
    """listed_by[k]: share in the record within k report weeks of the week the outbreak began."""
    lags = [(listed - began).days // 7 for began, listed, _ in known
            if cut - MATURE_FROM * WEEK <= began <= cut - MATURE_TO * WEEK]
    if len(lags) < 50:
        return None
    n = len(lags)
    counts = collections.Counter(min(k, LOOK_BACK) for k in lags)
    curve, total = [], 0
    for k in range(LOOK_BACK + 1):
        total += counts[k]
        curve.append(total / n)
    return curve


def usual(began_counts, week, years_back=(1, 2)):
    """Outbreaks that began in the same calendar week of earlier years: mean of their 3-week means."""
    vals = []
    for years in years_back:
        centre = week - 52 * years * WEEK
        vals.append(sum(began_counts.get(centre + d * WEEK, 0) for d in (-1, 0, 1)) / 3)
    return sum(vals) / len(vals)


def estimate(rows, cut, gap_weeks, by_state=False, cfg=DEFAULT):
    """Estimate, from reports up to the week starting `cut` only, the outbreaks that began up to
    `gap_weeks` weeks after it and are not in those reports."""
    known = [r for r in rows if r[1] <= cut]
    curve = listing_curve(known, cut)
    if curve is None:
        return None
    began_counts = collections.Counter(b for b, _, _ in known)
    yb = cfg['years']
    level = 1.0
    if cfg['level']:
        span = range(cfg['level'][1], cfg['level'][0] + 1)
        seen = sum(began_counts.get(cut - k * WEEK, 0) for k in span)
        expected = sum(usual(began_counts, cut - k * WEEK, yb) * curve[k] for k in span)
        level = min(max(seen / expected, LEVEL_LIMITS[0]), LEVEL_LIMITS[1]) if expected else 1.0
    weeks, total = [], 0.0
    for k in range(LOOK_BACK, -gap_weeks - 1, -1):          # k weeks before the cut-off; negative = after it
        week = cut - k * WEEK
        norm = usual(began_counts, week, yb) * level
        dark = norm * (1 - (curve[k] if k >= 0 else 0.0))
        total += dark
        weeks.append({'week_start': week.isoformat(), 'in_the_record': began_counts.get(week, 0) if k >= 0 else 0,
                      'expected_in_all': round(norm, 1), 'expected_not_yet_listed': round(dark, 1),
                      'covered_by_the_record': k >= 0})
    result = {'estimate': total, 'level': level, 'weeks': weeks, 'curve': curve}
    if by_state:
        states = collections.Counter()
        state_counts = collections.defaultdict(collections.Counter)
        for b, _, s in known:
            state_counts[s][b] += 1
        for s, counts in state_counts.items():
            for k in range(LOOK_BACK, -gap_weeks - 1, -1):
                states[s] += usual(counts, cut - k * WEEK, yb) * level * (1 - (curve[k] if k >= 0 else 0.0))
        result['states'] = states
    return result


def revealed(rows, cut, gap_weeks):
    """What later reports showed: outbreaks that had begun by then and were not in reports up to `cut`."""
    return sum(1 for began, listed, _ in rows if listed > cut and began <= cut + gap_weeks * WEEK)


def back_test(rows, gap_weeks, last_report, cfg=DEFAULT, until=None):
    """Hide the record after each past week in turn, estimate, and compare with what later reports revealed."""
    runs = []
    cut = monday(dt.date(2015, 1, 5))
    while cut <= last_report - (gap_weeks + TRUTH_NEEDS) * WEEK and (until is None or cut.year < until):
        est = estimate(rows, cut, gap_weeks, cfg=cfg)
        if est:
            runs.append({'record_ended': (cut + dt.timedelta(days=6)).isoformat(), 'estimated': round(est['estimate']),
                         'revealed_later': revealed(rows, cut, gap_weeks)})
        cut += WEEK
    return runs


def score(runs):
    if not runs:
        return None
    ratios = sorted(r['revealed_later'] / r['estimated'] for r in runs if r['estimated'])
    errors = sorted(abs(r['estimated'] - r['revealed_later']) / r['revealed_later'] for r in runs if r['revealed_later'])
    naive = st.median(r['revealed_later'] for r in runs)

    def at(vals, q):
        return vals[min(len(vals) - 1, int(q * len(vals)))]
    return {'estimates_tested': len(runs),
            'median_error_pct': round(100 * st.median(errors), 1),
            'within_25_pct_share': round(100 * sum(e <= 0.25 for e in errors) / len(errors), 1),
            'within_50_pct_share': round(100 * sum(e <= 0.5 for e in errors) / len(errors), 1),
            'revealed_over_estimated_p10': round(at(ratios, 0.1), 2),
            'revealed_over_estimated_p50': round(at(ratios, 0.5), 2),
            'revealed_over_estimated_p90': round(at(ratios, 0.9), 2),
            'median_revealed': naive}


def choose(rows, gap_weeks, last_report):
    """Pick the settings with the smallest middle error on cut-offs before TEST_FROM. The test years are not looked at."""
    tried = []
    for cfg in CHOICES:
        runs = back_test(rows, gap_weeks, last_report, cfg, until=TEST_FROM)
        tried.append((score(runs)['median_error_pct'], cfg))
    tried.sort(key=lambda t: t[0])
    return tried[0][1], [{'usual_from_years_back': list(c['years']), 'level_from_weeks_before': list(c['level']) if c['level'] else None,
                          'median_error_pct_before_%d' % TEST_FROM: e} for e, c in tried]


def main():
    rows = load()
    last_report = max(listed for _, listed, _ in rows)
    record_ends = last_report + dt.timedelta(days=6)
    today = dt.date.today()
    gap = max(0, -(-(today - record_ends).days // 7))          # whole weeks since the record ended, rounded up
    cfg, tried = choose(rows, gap, last_report)
    now = estimate(rows, last_report, gap, by_state=True, cfg=cfg)
    ahead = estimate(rows, last_report, gap + 26, cfg=cfg)     # lets the page keep counting on later days

    runs = back_test(rows, gap, last_report, cfg)
    headline = score([r for r in runs if int(r['record_ended'][:4]) >= TEST_FROM])
    earlier = score([r for r in runs if int(r['record_ended'][:4]) < TEST_FROM])
    by_year = [{'year': y, **score([r for r in runs if int(r['record_ended'][:4]) == y])}
               for y in sorted({int(r['record_ended'][:4]) for r in runs})]
    low = now['estimate'] * headline['revealed_over_estimated_p10']
    high = now['estimate'] * headline['revealed_over_estimated_p90']
    since = sum(w['expected_not_yet_listed'] for w in now['weeks'] if not w['covered_by_the_record'])
    states = [{'state': s, 'estimate': round(v)} for s, v in now['states'].most_common() if round(v) >= 1]
    out = {
        'about': 'An estimate of the outbreaks that have begun and are not in the public weekly record yet. '
                 'It is a count of gaps in the record. It does not predict disease and it is not an early warning.',
        'made_on': today.isoformat(),
        'record_ends': record_ends.isoformat(),
        'weeks_since_the_record_ended': gap,
        'estimate': round(now['estimate']),
        'likely_range': [int(round(low, -1)), int(round(high, -1))],
        'range_meaning': 'In the test, what later reports revealed fell inside the matching range eight times in ten.',
        'began_after_the_record_ended': round(since),
        'began_in_weeks_the_record_covers': round(now['estimate'] - since),
        'this_year_against_usual': round(now['level'], 2),
        'per_day_now': round(now['weeks'][-1]['expected_in_all'] / 7, 1),
        'weeks': now['weeks'],
        'weeks_ahead': [w for w in ahead['weeks'] if w['week_start'] > now['weeks'][-1]['week_start']],
        'states': states,
        'listed_within_weeks': [{'weeks': k, 'share_pct': round(100 * now['curve'][k], 1)} for k in (0, 1, 2, 4, 8, 13, 26)],
        'test': {
            'how': 'For every week from 2015 on, the record was cut off at that week, the estimate was made from '
                   'what was left, and it was compared with what later reports revealed for the same span '
                   '(%d weeks past the cut-off). Two settings were chosen on cut-offs before %d; the later years were '
                   'not used to choose anything.' % (gap, TEST_FROM),
            'headline_from': TEST_FROM,
            'settings_tried_on_earlier_years_only': tried,
            'headline': headline,
            'earlier_years': earlier,
            'by_year': by_year,
            'runs': [r for r in runs if int(r['record_ended'][:4]) >= TEST_FROM - 2],
        },
    }
    for folder in (DATA, SITE):
        with open(os.path.join(folder, 'nowcast.json'), 'w') as fh:
            json.dump(out, fh, separators=(',', ':'))
    print('record ends %s, %d weeks ago. Estimated not yet in the record: %d (likely %d to %d); %d began after it ended'
          % (record_ends, gap, out['estimate'], out['likely_range'][0], out['likely_range'][1], out['began_after_the_record_ended']))
    print('chosen:', cfg)
    for t in tried:
        print('  ', t)
    print('test from %d:' % TEST_FROM, headline)
    print('earlier:', earlier)
    for y in by_year:
        print(y)


if __name__ == '__main__':
    main()
