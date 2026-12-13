#!/usr/bin/env python3
"""Two plain facts from the government's own note on each outbreak: where it happened, and what the
investigators named as the source.

The notes are short free text ("Cases reported from Girls Hostel ... all had consumed food at a marriage
function ... water samples found non-potable"). These rules look for a small set of words; they do not
guess. A note that names nothing is "not named", which is not the same as "none": the reader keeps only
part of many notes, so some settings and sources are missed. Counts from these columns are floors.

    setting   school or hostel | wedding, feast or other gathering | jail or other institution | not named
    source    food | water | mosquitoes | not named        (more than one can be named: joined with " + ")
"""
import re

SETTINGS = [
    ('school or hostel', re.compile(r'\b(school|hostel|anganwadi|aanganwadi|madrasa|madarsa|college|ashram ?shala|vidyalaya|mid[- ]?day[- ]?meal|residential school|students?)\b', re.I)),
    ('wedding, feast or other gathering', re.compile(r'\b(wedding|marriage|feast|function|ceremony|ceremonial|reception|bhandara|prasad|party|funeral|festival|mela|jatra|community meal|social gathering|religious gathering|bhoj)\b', re.I)),
    ('jail or other institution', re.compile(r'\b(jail|prison|orphanage|old age home|shelter home|rehabilitation cent(?:re|er)|barracks|police training|army camp|labou?r camp|brick kiln)\b', re.I)),
]
SOURCES = [
    ('food', re.compile(r'\b(consum\w+ (?:of )?(?:\w+ ){0,3}(?:food|meal|prasad|sweets?|milk|meat|fish|chicken|rice|curd|egg|mushroom)|food (?:poison\w*|samples?|items?)|stale food|contaminated food|ate (?:\w+ ){0,3}(?:food|meal))\b', re.I)),
    ('water', re.compile(r'\b(contaminat\w+ (?:of )?(?:\w+ ){0,2}water|water (?:\w+ ){0,3}(?:non[- ]?potable|unfit|contaminated|not potable)|pipe ?line leak\w*|leakages? in (?:\w+ ){0,3}pipe\w*|non[- ]?potable|unfit for (?:drinking|potable))\b', re.I)),
    ('mosquitoes', re.compile(r'\b(larva\w*|breeding (?:sites?|places?|sources?)|aedes|anopheles|culex|house index|breteau|container index|entomolog\w+|vector (?:survey|indices|density|control))\b', re.I)),
]


def setting(note):
    for name, rx in SETTINGS:
        if rx.search(note or ''):
            return name
    return 'not named'


def source(note):
    found = [name for name, rx in SOURCES if rx.search(note or '')]
    return ' + '.join(found) if found else 'not named'
