#!/usr/bin/env python3
"""Three plain facts from the government's own note on each outbreak: where it happened, what the
investigators named as the source, and what the laboratory had found when the outbreak was listed.

The notes are short free text ("Cases reported from Girls Hostel ... all had consumed food at a marriage
function ... water samples found non-potable"). These rules look for a small set of words; they do not
guess. A note that names nothing is "not named", which is not the same as "none": the rules look for a
fixed set of words and miss anything said another way. Counts from these columns are floors.

    setting   school or hostel | wedding, feast or other gathering | jail or other institution | not named
    source    food | water | mosquitoes | not named        (more than one can be named: joined with " + ")
    lab       positive result | result awaited | no positive result | no samples mentioned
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


POSITIVE = re.compile(r'\b(?:found|tested|were|was|came|turned|showed?)\s+(?:to be\s+)?(?:\w+\s+){0,3}positive\b|\bpositive for\b|\bconfirmed (?:for|as|by)\b|\b(?:shown?|showed|showing|had|revealed) (?:the )?growth of (?!any)|\bgrowth of (?:v\.|vibrio|e\.? ?coli|salmonella|shigella|staph)', re.I)
AWAITED = re.compile(r'\b(?:results?|reports?)\s+(?:is |are |were |was )?(?:still )?awaited\b|\bawaited\b', re.I)
NEGATIVE = re.compile(r'\bnegative\b|\bno (?:growth|pathogen\w*|entero[- ]?pathogen\w*)|\bdid not show (?:any )?(?:bacterial )?growth', re.I)
SAMPLES = re.compile(r'\bsamples?\b|\bswabs?\b|\bslides?\b|\bsmears?\b|\bsera\b', re.I)


def lab(note):
    """What the note says the laboratory found, at the time the outbreak was listed.

    positive result | result awaited | no positive result | no samples mentioned"""
    note = note or ''
    if POSITIVE.search(note):
        return 'positive result'
    if AWAITED.search(note):
        return 'result awaited'
    if NEGATIVE.search(note) or SAMPLES.search(note):
        return 'no positive result'
    return 'no samples mentioned'


def setting(note):
    for name, rx in SETTINGS:
        if rx.search(note or ''):
            return name
    return 'not named'


def source(note):
    found = [name for name, rx in SOURCES if rx.search(note or '')]
    return ' + '.join(found) if found else 'not named'
