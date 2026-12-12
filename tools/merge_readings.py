#!/usr/bin/env python3
"""Settle two readings of the same reports, cell by cell.

The reports were read twice with two versions of the reader. The later version recovers text that sits
outside its table cell (it fills most blank districts and diseases), but on a few old layouts it put
stray words into a cell the earlier version had read correctly. Neither reading is better everywhere,
so where they disagree this takes, for each cell, the value that can be checked:

  district, state   the pair that names a real district of that state
  disease           the value that is a known disease
  dates             the value that is a real date between 2008 and now
  cases, deaths     the later reading, unless it is empty and the earlier one is not

When neither or both can be checked, the later reading stands. A row that takes any value from the
earlier reading is flagged `from_earlier_reading:<fields>`. Reports where the two readings found a
different number of rows are taken whole from the later reading.

    python3 tools/merge_readings.py EARLIER.csv LATER.csv OUT.csv
"""
import collections
import csv
import datetime as dt
import sys

import build_data as bd


def good_date(text):
    try:
        return 2008 <= dt.date.fromisoformat(text).year <= dt.date.today().year
    except ValueError:
        return False


def settle(old, new, places):
    """Return (row, fields taken from the earlier reading)."""
    out, took = dict(new), []
    flags = new['flags'].split(';')
    # place
    if (old['state'], old['district']) != (new['state'], new['district']) and 'district_not_found' not in flags:
        pairs = [(new['state'], new['district']), (new['state'], old['district']),
                 (old['state'], old['district']), (old['state'], new['district'])]
        how = [places.find(s, d)[3] if s and d else 'none' for s, d in pairs]
        pick = next((i for i, h in enumerate(how) if h == 'exact'), None)
        if pick is None:
            pick = next((i for i, h in enumerate(how) if h == 'close'), 0)
        if pick == 0 and not new['district'] and old['district'] and how[1] != 'none':
            pick = 1
        state, district = pairs[pick]
        if state != new['state']:
            took.append('state')
        if district != new['district']:
            took.append('district')
        out['state'], out['district'] = state, district
    # disease
    known = lambda d: bd.disease_group(d) not in ('Other', 'Not stated')
    if old['disease'] != new['disease'] and not known(new['disease']) and known(old['disease']):
        out['disease'] = old['disease']
        took.append('disease')
    # dates
    for f in ('start_date', 'report_date'):
        if old[f] != new[f] and old[f] and good_date(old[f]) and not (new[f] and good_date(new[f])):
            out[f] = old[f]
            took.append(f)
    # counts
    for f in ('cases', 'deaths'):
        if old[f] != new[f] and not new[f].strip() and old[f].strip():
            out[f] = old[f]
            took.append(f)
    if not new['uid'] and old['uid']:
        out['uid'] = old['uid']
    if took:
        out['flags'] = ';'.join([f for f in flags if f] + ['from_earlier_reading:' + '+'.join(took)])
    return out, took


def main():
    earlier, later, target = sys.argv[1:4]
    csv.field_size_limit(10 ** 9)
    old_by = collections.defaultdict(list)
    with open(earlier) as fh:
        for r in csv.DictReader(fh):
            old_by[r['source']].append(r)
    with open(later) as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames
        new_by = collections.defaultdict(list)
        for r in reader:
            new_by[r['source']].append(r)
    places = bd.Places()
    took_all, whole, rows = collections.Counter(), 0, []
    for source, new_rows in new_by.items():
        old_rows = old_by.get(source, [])
        if len(old_rows) != len(new_rows):
            whole += 1
            rows += new_rows
            continue
        for a, b in zip(old_rows, new_rows):
            row, took = settle(a, b, places)
            took_all.update(took)
            rows.append(row)
    with open(target, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\r\n')
        w.writeheader()
        w.writerows(rows)
    print('%d rows; cells taken from the earlier reading: %s; %d reports taken whole from the later reading'
          % (len(rows), dict(took_all), whole))


if __name__ == '__main__':
    main()
