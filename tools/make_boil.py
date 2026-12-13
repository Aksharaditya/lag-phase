#!/usr/bin/env python3
"""Give every hand-drawn icon in site/icons/ a "boil": the line wobbles as if it were redrawn each frame.

Each icon is an SVG the pages use as a mask. This wraps the icon's drawing in a group and adds four
versions of a small displacement filter to the file itself; a CSS animation inside the SVG steps through
them, about seven drawings a second. So the boil travels with the icon: no script and no rule on any page.
A reader who asks for reduced motion gets the still drawing.

    python3 tools/make_boil.py            # safe to run again: an icon that already boils is left alone
    python3 tools/make_boil.py --still    # take the boil out again
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.join(HERE, '..', 'site', 'icons')
SEEDS = (3, 11, 24, 37)
WAVE, PUSH, FRAME = 0.22, 0.9, 0.14       # waves per unit of the 24-unit drawing; how far a line moves; seconds a drawing stays


def boil_defs():
    filters = ''.join(
        '<filter id="b%d" x="-8%%" y="-8%%" width="116%%" height="116%%">'
        '<feTurbulence type="fractalNoise" baseFrequency="%s" numOctaves="1" seed="%d" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="%s" xChannelSelector="R" yChannelSelector="G"/>'
        '</filter>' % (i, WAVE, seed, PUSH) for i, seed in enumerate(SEEDS, 1))
    steps = ''.join('%d%%{filter:url(#b%d)}' % (round(100 * (i - 1) / len(SEEDS)), i) for i in range(1, len(SEEDS) + 1))
    style = ('<style>.boil{filter:url(#b1);animation:boil %ss steps(1) infinite}@keyframes boil{%s}'
             '@media (prefers-reduced-motion:reduce){.boil{animation:none;filter:none}}</style>'
             % (round(FRAME * len(SEEDS), 2), steps))
    return '<defs>' + filters + style + '</defs>'


def main():
    still = '--still' in sys.argv
    for path in sorted(glob.glob(os.path.join(ICONS, '*.svg'))):
        text = open(path).read()
        got = re.match(r'(?s)(<svg\b[^>]*>)(.*)(</svg>\s*)$', text)
        if not got:
            print('left alone (not read):', os.path.basename(path))
            continue
        head, body, tail = got.groups()
        boiling = re.match(r'(?s)<defs><filter id="b1".*?</defs><g class="boil">(.*)</g>$', body)
        if boiling:
            body = boiling.group(1)
        if not still:
            body = boil_defs() + '<g class="boil">' + body + '</g>'
        open(path, 'w').write(head + body + tail)
        print('boils:' if not still else 'still:', os.path.basename(path))


if __name__ == '__main__':
    main()
