"""Look in the Internet Archive's Wayback Machine for weekly reports whose link on the IDSP site is dead.

Usage: python3 tools/fetch_from_archive.py <cache_dir>
For every report in the cache manifest that has no file, ask the Wayback Machine for its newest saved
copy of the same link, download the copy exactly as it was saved, and keep it only if it is a real PDF.
The manifest and data/reports.json then record the file name and the archive link it came from, so the
site can say which reports were read from the archive and not from the government site.
"""
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'


def newest_copy(url):
    q = 'https://archive.org/wayback/available?url=' + urllib.parse.quote(url, safe='')
    req = urllib.request.Request(q, headers={'User-Agent': UA})
    snap = json.load(urllib.request.urlopen(req, timeout=30)).get('archived_snapshots', {}).get('closest')
    if not snap or snap.get('status') != '200':
        return None
    return snap['timestamp'], snap['url'].split('/', 5)[5]      # the link as the archive saved it


def main(cache):
    path = os.path.join(cache, 'manifest.json')
    manifest = json.load(open(path))
    found = 0
    for r in manifest:
        if r.get('file'):
            continue
        name = f"{r['year']}_{r['week']:02d}.pdf"
        out = os.path.join(cache, name)
        try:
            copy = newest_copy(r['url'])
            if not copy:                                    # an old link by server number: same path on the main site
                copy = newest_copy('https://www.idsp.mohfw.gov.in/' + r['url'].split('/', 3)[3])
        except Exception as e:
            print(r['year'], r['week'], 'archive lookup failed:', repr(e)[:80], flush=True)
            continue
        if not copy:
            print(r['year'], r['week'], 'not in the archive', flush=True)
            continue
        stamp, saved = copy
        raw = f'https://web.archive.org/web/{stamp}id_/{saved}'  # id_ = the bytes as saved, no archive banner
        for attempt in range(2):                             # the archive sometimes answers "too many requests"
            subprocess.run(['curl', '-s', '-L', '-m', '120', '-A', UA, '-o', out, raw])
            ok = os.path.exists(out) and open(out, 'rb').read(4) == b'%PDF'
            if ok:
                break
            time.sleep(20)
        if not ok:
            if os.path.exists(out):
                os.replace(out, out + '.bad')
            print(r['year'], r['week'], 'archive copy is not a PDF', flush=True)
        else:
            r['file'] = name
            r['archive_url'] = f'https://web.archive.org/web/{stamp}/{saved}'
            found += 1
            print(r['year'], r['week'], 'saved from the archive,', os.path.getsize(out), 'bytes', flush=True)
        time.sleep(1.5)
    json.dump(manifest, open(path, 'w'), indent=1)
    json.dump(manifest, open(os.path.join(ROOT, 'data', 'reports.json'), 'w'), indent=1)
    still = [f"{r['year']} week {r['week']}" for r in manifest if not r.get('file')]
    print(f'finished: {found} reports recovered; still missing: {", ".join(still) or "none"}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
