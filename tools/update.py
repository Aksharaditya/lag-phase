"""Keep reading: check the government list for weekly reports we have not read yet, read them, and rebuild.

Usage: python3 tools/update.py <cache_dir>
Run by .github/workflows/weekly.yml every week, and safe to run by hand. It needs none of the old PDFs:
data/outbreaks_raw_files.jsonl records which reports have been read, so only new ones are downloaded and read.

Steps: fetch the listing page -> find links that are not in data/reports.json -> download each new report ->
read it with the same reader (tools/parse_reports.py) -> rebuild every number (tools/build_data.py) and the
blind-spot score (tools/blindspot.py) -> write site/data/status.json with the date of this check.

If the government site cannot be reached, nothing is changed except the status file, which says so.
"""
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import blindspot              # noqa: E402
import build_data             # noqa: E402
import fetch_reports as fr    # noqa: E402
import parse_reports          # noqa: E402


def fresh_listing(cache, known):
    """The listing page gives week numbers only. The year is worked out by walking down the page, so the
    walk has to start in the right year: try this year and last year, keep the one that agrees with the
    reports we already know."""
    path = os.path.join(cache, 'listing.html')
    if os.path.exists(path):
        os.remove(path)
    week_of = {r['url']: (r['year'], r['week']) for r in known}
    best, best_score = [], -1
    for first in (dt.date.today().year, dt.date.today().year - 1):
        got = fr.listing(cache, first)
        score = sum(week_of.get(r['url']) == (r['year'], r['week']) for r in got)
        if score > best_score:
            best, best_score = got, score
    return best, best_score


def main(cache):
    os.makedirs(cache, exist_ok=True)
    reports_path = os.path.join(ROOT, 'data', 'reports.json')
    known = json.load(open(reports_path))
    status = {'checked_on': dt.date.today().isoformat(), 'listing_reached': False, 'new_reports': [], 'note': ''}
    try:
        listed, agree = fresh_listing(cache, known)
    except Exception as e:
        listed, agree = [], 0
        status['note'] = 'listing could not be read: ' + repr(e)[:100]
    if len(listed) >= 100 and agree >= 0.8 * len(known):
        status['listing_reached'] = True
        urls = {r['url'] for r in known}
        names = {r['file'] for r in known if r.get('file')}
        for r in listed:
            if r['url'] in urls:
                continue
            name = f"{r['year']}_{r['week']:02d}.pdf"
            if name in names:                               # the list now gives another link for a week already read
                status['note'] += f'{name} has a new link, left as first read. '
                continue
            out = os.path.join(cache, name)
            fr.curl(fr.direct(r['url']), out)
            if os.path.exists(out) and open(out, 'rb').read(4) == b'%PDF':
                known.append({'year': r['year'], 'week': r['week'], 'url': r['url'], 'file': name})
                names.add(name)
                status['new_reports'].append(f"{r['year']} week {r['week']}")
            else:
                status['note'] += f'{name} is listed but did not download as a PDF. '
    elif not status['note']:
        status['note'] = 'the government listing page was not reachable or did not look right; nothing was changed'

    if status['new_reports']:
        known.sort(key=lambda r: (-r['year'], -r['week']))
        json.dump(known, open(reports_path, 'w'), indent=1)
        json.dump(known, open(os.path.join(cache, 'manifest.json'), 'w'), indent=1)
        parse_reports.main(cache, os.path.join(ROOT, 'data', 'outbreaks_raw.csv'))    # reads only the new ones
        build_data.main()
        blindspot.main()

    read = [json.loads(line) for line in open(os.path.join(ROOT, 'data', 'outbreaks_raw_files.jsonl')) if line.strip()]
    week_of = {r['file']: (r['year'], r['week']) for r in known if r.get('file')}
    status['reports_read'] = len(read)
    status['newest_report_read'] = list(max(week_of[f['file']] for f in read if f['file'] in week_of))
    json.dump(status, open(os.path.join(ROOT, 'site', 'data', 'status.json'), 'w'), indent=1)
    print(json.dumps(status))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', 'cache', 'idsp_pdfs'))
