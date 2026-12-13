#!/usr/bin/env python3
"""What to fix: the two records turned into a list a State surveillance unit can act on.

Reads data/two_records.json and writes, State by State, four kinds of item:
  add     a press-reported outbreak, with its source, that is not in the public weekly record
  deaths  an outbreak in both records where the news reported more deaths than the government row prints
  name    an outbreak the record lists as another disease
  since   a press-reported outbreak from weeks the public record has not reached yet

It finds nothing new: every item is an entry of two_records.json, sorted by what there is to do about it.
A press count can be wrong and a State's own files may already hold the outbreak, so each item is
something to check, with the page to check it against.

    python3 tools/fix_list.py        # writes site/data/fix_list.json and site/data/lag-phase-fix-list.csv
"""
import collections
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
DO = {'add': 'Not in the public weekly record: check, and add it',
      'deaths': 'The news reported more deaths than the row prints: check the count',
      'name': 'Listed as another disease: check the diagnosis',
      'since': 'Reported since the public record ends: not yet in any weekly report'}


def kind(o):
    if o['verdict'] == 'not in the record':
        return 'add'
    if o['verdict'] == 'after the record ends':
        return 'since'
    if o['verdict'] == 'under another name':
        return 'name'
    # only where the government row names the same place as the news, the same rule as the site's deaths figure
    if o['verdict'] == 'in both' and o.get('matched_by') == 'the place named' and (o.get('deaths_reported') or 0) > (o.get('record_deaths') or 0):
        return 'deaths'
    return None


def main():
    t = json.load(open(os.path.join(ROOT, 'data', 'two_records.json')))
    items = []
    for o in t['outbreaks']:
        k = kind(o)
        if not k:
            continue
        row = (o.get('record_rows') or [{}])[0]
        items.append({
            'kind': k, 'to_do': DO[k], 'state': o['state'], 'district': o['district'], 'place': o.get('place') or '',
            'illness_in_the_news': o.get('disease') or '', 'first_news_report': o['first_press_date'],
            'ill_in_the_news': o.get('cases_reported'), 'deaths_in_the_news': o.get('deaths_reported'),
            'deaths_confirmed_by_officials': o.get('deaths_official'),
            'government_row': row.get('uid') or '', 'row_lists_it_as': ', '.join(o.get('record_calls_it') or []),
            'cases_in_the_row': o.get('record_cases'), 'deaths_in_the_row': o.get('record_deaths'),
            'news_report': o['first_press_url'], 'government_page': row.get('url') or '',
        })
    order = {'add': 0, 'deaths': 1, 'name': 2, 'since': 3}
    items.sort(key=lambda x: (x['state'], order[x['kind']], x['first_news_report']))
    by_state = collections.OrderedDict()
    for x in items:
        by_state.setdefault(x['state'], collections.Counter())[x['kind']] += 1
    counts = collections.Counter(x['kind'] for x in items)
    out = {
        'about': __doc__.split('\n\n')[1].replace('\n', ' ').strip() + ' ' + __doc__.split('\n\n')[2].replace('\n', ' ').strip(),
        'made_on': t['made_on'], 'record_ends': t['record_ends'],
        'what_to_do': DO, 'counts': {k: counts.get(k, 0) for k in DO}, 'items_in_all': len(items),
        'deaths_in_the_news_not_in_the_rows': sum((x['deaths_in_the_news'] or 0) - (x['deaths_in_the_row'] or 0) for x in items if x['kind'] == 'deaths'),
        'states': [{'state': s, **{k: c.get(k, 0) for k in DO}, 'items': sum(c.values())}
                   for s, c in sorted(by_state.items(), key=lambda kv: -sum(kv[1].values()))],
        'items': items,
    }
    json.dump(out, open(os.path.join(ROOT, 'site', 'data', 'fix_list.json'), 'w'), indent=1, ensure_ascii=False)
    with open(os.path.join(ROOT, 'site', 'data', 'lag-phase-fix-list.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(items[0].keys()))
        w.writeheader()
        w.writerows(items)
    print(out['counts'], 'items', len(items), 'states', len(by_state), 'deaths gap', out['deaths_in_the_news_not_in_the_rows'])


if __name__ == '__main__':
    main()
