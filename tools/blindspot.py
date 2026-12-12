"""Blind-spot score: where is the next outbreak most likely to be reported slowly? Tested on years it never saw.

The question for one outbreak: did the record take more than 7 days from the start to the report?
    yes      on-time row with a delay over 7 days, or late-list row whose floor is over 7 days
    no       on-time row with a delay of 7 days or less
    unknown  late-list row whose floor is 7 days or less (it may or may not have passed 7): left out

The score for a district is its share of "yes" in the past, pulled towards its state's share when the
district has few outbreaks (a district with 2 outbreaks, both slow, is not called 100% slow), and the
state's share is pulled towards the country's in the same way. Older years count less than recent ones.

The test is the point. The score is built from the reports up to a cut-off year, and then checked against
the years after it, which it has not seen. If districts with a high score do not go on to report slowly
more often than districts with a low score, the score is worth nothing, and this file says so.

The disease matters too (a food poisoning is noticed at once; dengue and measles are not), so the chance
for one outbreak combines the district's score with the disease group's own share of "yes".

Three sets of years, kept apart:
    the settings (how hard to pull, how fast old years fade) are chosen on 2017-2019, using reports to 2016
    the score is then built from reports up to the cut-off (2022)
    and tested ONCE on the years after it (2023 onwards), which played no part in either step

The country as a whole reported faster after 2022, so the score ranks places and diseases correctly more
often than chance, but its percentages run high. The site shows it as "times the country's share".

This predicts slow REPORTING. It does not predict disease, and it is not an early warning of an outbreak.

Usage:  python3 tools/blindspot.py [last_training_year]      (default 2022)
Output: data/blindspot.json and site/data/blindspot.json
"""
import collections
import csv
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = 7            # days
PULL_DISTRICT = 8   # a district's own record counts fully only once it has well over this many outbreaks
PULL_STATE = 20
HALF_LIFE = 4.0     # years: an outbreak 4 years before the cut-off counts half as much as one in the last year
MIN_TEST = 5        # districts with fewer outbreaks than this in the test years are not put in the bands


def outcome(r):
    if r['kind'] == 'on_time':
        return int(int(r['delay_days']) > MARK)
    if r['kind'] == 'late':
        return 1 if int(r['delay_min_days']) > MARK else None
    return None


def load():
    rows = []
    with open(os.path.join(ROOT, 'data', 'outbreaks.csv')) as fh:
        for r in csv.DictReader(fh):
            y = outcome(r)
            if y is None or r['match'] not in ('exact', 'other_state', 'close'):
                continue
            rows.append({'year': int(r['year']), 'state': r['state'], 'district': r['district_matched'],
                         'group': r['disease_group'], 'slow': y, 'lat': r['lat'], 'lon': r['lon']})
    return rows


def fit(rows, upto):
    """Scores from every outbreak in or before the year `upto`."""
    w = lambda r: 0.5 ** ((upto - r['year']) / HALF_LIFE)
    nat = [0.0, 0.0]
    st = collections.defaultdict(lambda: [0.0, 0.0])
    di = collections.defaultdict(lambda: [0.0, 0.0, 0, 0])
    for r in rows:
        if r['year'] > upto:
            continue
        k = w(r)
        nat[0] += k * r['slow']; nat[1] += k
        st[r['state']][0] += k * r['slow']; st[r['state']][1] += k
        d = di[(r['state'], r['district'])]
        d[0] += k * r['slow']; d[1] += k; d[2] += r['slow']; d[3] += 1
    p_nat = nat[0] / nat[1]
    p_state = {s: (a + PULL_STATE * p_nat) / (n + PULL_STATE) for s, (a, n) in st.items()}
    score = {}
    for (s, d), (a, n, slow, count) in di.items():
        score[(s, d)] = ((a + PULL_DISTRICT * p_state[s]) / (n + PULL_DISTRICT), slow, count)
    gr = collections.defaultdict(lambda: [0.0, 0.0])
    for r in rows:
        if r['year'] <= upto:
            gr[r['group']][0] += w(r) * r['slow']; gr[r['group']][1] += w(r)
    p_group = {g: (a + PULL_STATE * p_nat) / (n + PULL_STATE) for g, (a, n) in gr.items()}
    return p_nat, p_state, score, p_group


def logit(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def combine(p_place, p_disease, p_nat):
    """Chance for one outbreak: the place's share, moved up or down by how the disease compares with the country."""
    return 1 / (1 + math.exp(-(logit(p_place) + logit(p_disease) - logit(p_nat))))


def auc(pairs):
    """Chance that a slow outbreak had a higher score than a not-slow one (0.5 = no better than a coin)."""
    pairs = sorted(pairs)
    pos = sum(y for _, y in pairs)
    neg = len(pairs) - pos
    if not pos or not neg:
        return None
    rank_sum, i = 0.0, 0
    while i < len(pairs):
        j = i
        while j < len(pairs) and pairs[j][0] == pairs[i][0]:
            j += 1
        rank_sum += (i + 1 + j) / 2.0 * sum(y for _, y in pairs[i:j])     # ties share the middle rank
        i = j
    return round((rank_sum - pos * (pos + 1) / 2.0) / (pos * neg), 3)


def test(rows, upto, until=None):
    p_nat, p_state, score, p_group = fit(rows, upto)
    after = [r for r in rows if r['year'] > upto and (until is None or r['year'] <= until)]
    by = collections.defaultdict(lambda: [0, 0])
    full, place_only, state_only, disease_only = [], [], [], []
    unseen = 0
    for r in after:
        key = (r['state'], r['district'])
        if key in score:
            s = score[key][0]
        else:
            s = p_state.get(r['state'], p_nat)              # a district with no history gets its state's share
            unseen += 1
        g = p_group.get(r['group'], p_nat)
        full.append((combine(s, g, p_nat), r['slow']))
        place_only.append((s, r['slow']))
        state_only.append((p_state.get(r['state'], p_nat), r['slow']))
        disease_only.append((g, r['slow']))
        by[key][0] += r['slow']; by[key][1] += 1
    ranked = sorted(((score[k][0], k) for k in by if k in score and by[k][1] >= MIN_TEST))
    bands = []
    for b in range(5):
        part = ranked[len(ranked) * b // 5: len(ranked) * (b + 1) // 5]
        slow = sum(by[k][0] for _, k in part)
        n = sum(by[k][1] for _, k in part)
        bands.append({'band': b + 1, 'districts': len(part), 'outbreaks': n, 'slow': slow,
                      'slow_pct': round(100.0 * slow / n, 1) if n else None,
                      'score_from': round(100 * part[0][0], 1) if part else None,
                      'score_to': round(100 * part[-1][0], 1) if part else None})
    slow_all = sum(y for _, y in full)

    # How much of this is the district, and does it last? (Asked for by the adversarial review of the test.)
    top = {k for _, k in ranked[len(ranked) * 4 // 5:]}
    bottom = {k for _, k in ranked[:len(ranked) // 5]}
    by_year = []
    for year in sorted({r['year'] for r in after}):
        part = [r for r in after if r['year'] == year]
        share = lambda keys: [sum(r['slow'] for r in part if (r['state'], r['district']) in keys),
                              sum(1 for r in part if (r['state'], r['district']) in keys)]
        t, b_ = share(top), share(bottom)
        pairs = [(combine(score[(r['state'], r['district'])][0] if (r['state'], r['district']) in score
                          else p_state.get(r['state'], p_nat), p_group.get(r['group'], p_nat), p_nat), r['slow']) for r in part]
        by_year.append({'year': year, 'outbreaks': len(part), 'slow_pct': round(100.0 * sum(r['slow'] for r in part) / len(part), 1),
                        'highest_fifth_slow_pct': round(100.0 * t[0] / t[1], 1) if t[1] else None,
                        'lowest_fifth_slow_pct': round(100.0 * b_[0] / b_[1], 1) if b_[1] else None,
                        'highest_vs_lowest': round((t[0] / t[1]) / (b_[0] / b_[1]), 2) if t[1] and b_[1] and b_[0] else None,
                        'auc': auc(pairs)})
    # the same gap after allowing for which diseases each fifth had: seen slow outbreaks over the number
    # expected from the diseases alone
    def seen_over_expected(keys):
        part = [r for r in after if (r['state'], r['district']) in keys]
        expected = sum(p_group.get(r['group'], p_nat) for r in part)
        return sum(r['slow'] for r in part) / expected if expected else None
    so_top, so_bottom = seen_over_expected(top), seen_over_expected(bottom)
    # the district score alone, compared only among outbreaks of the same disease
    within, weight = 0.0, 0
    groups = collections.defaultdict(list)
    for (sc, y), r in zip(place_only, after):
        groups[r['group']].append((sc, y))
    for g, pairs in groups.items():
        pos = sum(y for _, y in pairs)
        a = auc(pairs)
        if a is not None:
            within += a * pos * (len(pairs) - pos)
            weight += pos * (len(pairs) - pos)
    return {
        'trained_through': upto,
        'tested_on': [min(r['year'] for r in after), max(r['year'] for r in after)] if after else None,
        'test_outbreaks': len(full),
        'test_slow': slow_all,
        'test_slow_pct': round(100.0 * slow_all / len(full), 1) if full else None,
        'test_outbreaks_in_districts_with_no_history': unseen,
        'bands_lowest_to_highest_score': bands,
        'top_band_vs_bottom_band': (round(bands[4]['slow_pct'] / bands[0]['slow_pct'], 2)
                                    if bands[0]['slow_pct'] and bands[4]['slow_pct'] else None),
        'auc': auc(full),
        'auc_using_the_district_alone': auc(place_only),
        'auc_using_the_state_alone': auc(state_only),
        'auc_using_the_disease_alone': auc(disease_only),
        'predicted_slow_pct': round(100.0 * sum(p for p, _ in full) / len(full), 1) if full else None,
        'by_test_year': by_year,
        'top_band_vs_bottom_band_allowing_for_disease': round(so_top / so_bottom, 2) if so_top and so_bottom else None,
        'auc_of_the_district_among_outbreaks_of_the_same_disease': round(within / weight, 3) if weight else None,
        'auc_meaning': 'chance that a slow outbreak had a higher score than a not-slow one; 0.5 is a coin toss, 1 is perfect',
    }


def choose(rows):
    """Pick the settings on 2017-2019 using reports to 2016. The test years play no part."""
    global HALF_LIFE, PULL_DISTRICT
    tried = []
    for hl in (2.0, 4.0, 8.0):
        for pull in (4, 8, 16):
            HALF_LIFE, PULL_DISTRICT = hl, pull
            tried.append((test(rows, 2016, until=2019)['auc'], hl, pull))
    best = max(tried)
    HALF_LIFE, PULL_DISTRICT = best[1], best[2]
    return [{'half_life_years': hl, 'pull_district': pull, 'auc_2017_to_2019': a} for a, hl, pull in tried]


def main(upto=2022):
    rows = load()
    tried = choose(rows)
    result = test(rows, upto)
    earlier = [test(rows, y) for y in (2016, 2019) if y < upto]       # the same test from other cut-offs
    last = max(r['year'] for r in rows)
    p_nat, p_state, score, p_group = fit(rows, last)                    # the score shown on the site: all years
    place = {}
    for r in rows:
        place[(r['state'], r['district'])] = (r['lat'], r['lon'])
    districts = [{'state': s, 'name': d, 'score_pct': round(100 * v[0], 1),
                  'times_country': round(v[0] / p_nat, 2), 'slow': v[1], 'outbreaks': v[2],
                  'lat': round(float(place[(s, d)][0]), 2), 'lon': round(float(place[(s, d)][1]), 2)}
                 for (s, d), v in score.items()]
    districts.sort(key=lambda x: -x['score_pct'])
    for i, d in enumerate(districts, 1):
        d['rank'] = i
    out = {
        'about': ('Blind-spot score: the estimated chance, in per cent, that the next outbreak recorded in a district '
                  'takes more than %d days from start to report. It predicts slow reporting, not disease. '
                  'Late-list outbreaks whose floor is %d days or less are left out because they cannot be judged.' % (MARK, MARK)),
        'mark_days': MARK,
        'settings': {'pull_district': PULL_DISTRICT, 'pull_state': PULL_STATE, 'half_life_years': HALF_LIFE,
                     'min_test_outbreaks_per_district': MIN_TEST,
                     'how_chosen': 'best of the settings below on 2017-2019, using reports to 2016 only',
                     'tried': tried},
        'outbreaks_judged': len(rows),
        'country_pct': round(100 * p_nat, 1),
        'test': result,
        'same_test_from_earlier_cut_offs': earlier,
        'scores_use_reports_through': last,
        'states': sorted(({'name': s, 'score_pct': round(100 * p, 1), 'times_country': round(p / p_nat, 2)}
                          for s, p in p_state.items()), key=lambda x: -x['score_pct']),
        'diseases': sorted(({'name': g, 'score_pct': round(100 * p, 1), 'times_country': round(p / p_nat, 2)}
                            for g, p in p_group.items()), key=lambda x: -x['score_pct']),
        'how_to_combine': 'odds for one outbreak = district odds x disease odds / country odds (odds = p / (1 - p))',
        'districts': districts,
    }
    for folder in ('data', os.path.join('site', 'data')):
        with open(os.path.join(ROOT, folder, 'blindspot.json'), 'w') as fh:
            json.dump(out, fh, indent=1 if folder == 'data' else None, separators=None if folder == 'data' else (',', ':'))
    t = result
    print('%d outbreaks judged; trained through %d, tested on %s: %d outbreaks, %.1f%% slow'
          % (len(rows), upto, t['tested_on'], t['test_outbreaks'], t['test_slow_pct']))
    for b in t['bands_lowest_to_highest_score']:
        print('  band %d: %d districts, %d outbreaks, %s%% slow (score %s to %s)'
              % (b['band'], b['districts'], b['outbreaks'], b['slow_pct'], b['score_from'], b['score_to']))
    print('  settings chosen on 2017-2019: half-life %s years, pull %s' % (HALF_LIFE, PULL_DISTRICT))
    print('  top band vs bottom band: x%s; AUC %s (district alone %s, state alone %s, disease alone %s); predicted %s%% slow, seen %s%%'
          % (t['top_band_vs_bottom_band'], t['auc'], t['auc_using_the_district_alone'], t['auc_using_the_state_alone'],
             t['auc_using_the_disease_alone'], t['predicted_slow_pct'], t['test_slow_pct']))
    print('  allowing for disease: x%s; district among the same disease: AUC %s' % (
        t['top_band_vs_bottom_band_allowing_for_disease'], t['auc_of_the_district_among_outbreaks_of_the_same_disease']))
    for y in t['by_test_year']:
        print('    %d: %d outbreaks, highest fifth %s%% vs lowest %s%% (x%s), AUC %s' % (
            y['year'], y['outbreaks'], y['highest_fifth_slow_pct'], y['lowest_fifth_slow_pct'], y['highest_vs_lowest'], y['auc']))
    for e in earlier:
        print('  cut-off %d: x%s, AUC %s (state alone %s), %d outbreaks'
              % (e['trained_through'], e['top_band_vs_bottom_band'], e['auc'], e['auc_using_the_state_alone'], e['test_outbreaks']))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2022)
