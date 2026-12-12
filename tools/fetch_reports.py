"""Download every weekly outbreak report listed by India's Integrated Disease
Surveillance Programme (IDSP) into a local cache, one PDF per week.

Usage: python3 tools/fetch_reports.py <cache_dir>
The cache is kept outside the repository (the PDFs are about 600 MB in total).
Safe to re-run: files already downloaded are skipped. A manifest (manifest.json)
records year, week, source link and download status for every report.
"""
import html, json, os, re, subprocess, sys, time

LISTING = 'https://idsp.mohfw.gov.in/index4.php?lang=1&level=0&linkid=406&lid=3689'
UA = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
FIRST_YEAR_ON_PAGE = 2026      # the listing starts with the newest year and goes back to 2009

def curl(url, out):
    return subprocess.run(['curl', '-s', '-L', '-m', '90', '-A', UA, '-o', out, url]).returncode

def listing(cache, first_year=FIRST_YEAR_ON_PAGE):
    path = os.path.join(cache, 'listing.html')
    if not os.path.exists(path) or os.path.getsize(path) < 50000:
        curl(LISTING, path)
    page = open(path, errors='replace').read()
    reports, year, prev = [], first_year, 0
    for href, text in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page, flags=re.S | re.I):
        href = html.unescape(href)
        if '.pdf' not in href.lower() and 'drive.google' not in href.lower():
            continue
        label = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(text))).strip()
        m = re.match(r'(\d+)', label)
        if not m:
            continue
        week = int(m.group(1))
        if week < prev:            # week numbers restart: the list has moved back one year
            year -= 1
        prev = week
        reports.append({'year': year, 'week': week, 'url': href})
    return reports

def direct(url):
    m = re.search(r'drive\.google\.com/file/d/([^/]+)', url) or re.search(r'[?&]id=([^&]+)', url)
    if 'drive.google' in url and m:
        return 'https://drive.google.com/uc?export=download&id=' + m.group(1)
    return url.replace('http://', 'https://')

def main(cache):
    os.makedirs(cache, exist_ok=True)
    reports = listing(cache)
    done = failed = 0
    for r in reports:
        out = os.path.join(cache, f"{r['year']}_{r['week']:02d}.pdf")
        ok = os.path.exists(out) and open(out, 'rb').read(4) == b'%PDF'
        if not ok:
            curl(direct(r['url']), out)
            time.sleep(0.8)
            ok = os.path.exists(out) and open(out, 'rb').read(4) == b'%PDF'
            if not ok and os.path.exists(out):
                os.replace(out, out + '.bad')
        r['file'] = os.path.basename(out) if ok else None
        done += ok; failed += (not ok)
        if (done + failed) % 50 == 0:
            print(f'{done + failed}/{len(reports)} checked, {failed} failed', flush=True)
    json.dump(reports, open(os.path.join(cache, 'manifest.json'), 'w'), indent=1)
    print(f'finished: {done} reports saved, {failed} failed, of {len(reports)} listed', flush=True)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'cache/idsp_pdfs')
