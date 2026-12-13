#!/usr/bin/env python3
"""Cut one outbreak's row out of the government report page it was printed on, as a picture.

The front page shows the row for Indore (MP/IND/2026/01/16) exactly as the government printed it, so the
reader sees the report's own "0" under deaths. Nothing is redrawn: the page is rendered in grey and cropped
to the cells from the district to the date of reporting. Prints where the deaths figure sits in the
picture, as a share of its width and height, for the ring the page draws round it.

    python3 tools/make_row_picture.py ../cache/idsp_pdfs MP/IND/2026/01/16 site/img/indore-row.png
"""
import csv
import os
import sys

import fitz  # PyMuPDF

HERE = os.path.dirname(os.path.abspath(__file__))


def main(pdfs, uid, out):
    row = next(r for r in csv.DictReader(open(os.path.join(HERE, '..', 'data', 'outbreaks.csv'))) if r['uid'] == uid)
    page = fitz.open(os.path.join(pdfs, row['source']))[int(row['page']) - 1]
    code = page.search_for(uid)[0]
    words = [w for w in page.get_text('words') if code.y0 - 3 <= w[1] <= code.y0 + 3]
    district = next(w for w in words if w[4] == row['district'])
    deaths = next(w for w in words if w[4] == row['deaths'] and w[0] > district[2])
    dates = [w for w in words if w[0] > deaths[2] and '-' in w[4]]
    lines = sorted({round(x, 1) for d in page.get_drawings() for it in d['items'] for x in
                    ([it[1].x0, it[1].x1] if it[0] == 're' else [it[1].x, it[2].x] if it[0] == 'l' else [])})
    left = max([x for x in lines if x < district[0]] or [district[0] - 20])       # the cell's own left rule
    right = min([x for x in lines if x > dates[-1][2]] or [dates[-1][2] + 6])       # the right rule of the reporting date
    clip = fitz.Rect(left - 1, code.y0 - 5, right + 1, code.y0 + 56)
    pix = page.get_pixmap(matrix=fitz.Matrix(5, 5), clip=clip, colorspace=fitz.csGRAY)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pix.save(out)
    cases = next(w for w in words if w[4] == row['cases'] and w[0] > district[2])
    at = lambda w: [round(((w[0] + w[2]) / 2 - clip.x0) / clip.width, 3), round(((w[1] + w[3]) / 2 - clip.y0) / clip.height, 3)]
    print({'file': out, 'report': row['source'], 'page': int(row['page']), 'size': [pix.width, pix.height],
           'cases_at': at(cases), 'deaths_at': at(deaths)})


if __name__ == '__main__':
    main(*sys.argv[1:4])
