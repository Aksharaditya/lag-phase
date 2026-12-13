#!/usr/bin/env python3
"""Send data/ask_set.csv to Adaption's Adaptive Data, and save what comes back and whether the numbers survived.

The question-and-answer set is made by plain code from the site's data (tools/make_ask_set.py), so every answer is
right before it goes. Adaptive Data rephrases the set and scores it. Adaption rewrites text, and a rewrite can
change a number, so this script then checks by code that every number in each original answer is still in the
adapted answer, and writes that count beside Adaption's own score.

Needs an Adaption account and its key in the environment (ADAPTION_API_KEY) or in ../cache/secrets.env. The key
is never written to the repository. Calls follow Adaption's Python SDK (written against adaption 0.21).

    pip install "adaption>=0.9.0"
    python3 tools/adaption_run.py            # asks Adaption what the job would cost; starts nothing
    python3 tools/adaption_run.py --go       # runs it, waits, saves data/adaption/
    python3 tools/adaption_run.py --go --grounded   # the same, with each answer's facts given as context
"""
import csv
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.join(HERE, '..', 'data', 'ask_set.csv')
OUT = os.path.join(HERE, '..', 'data', 'adaption')
KEEP = ('Rephrase the questions the way a journalist, a health officer or a student would ask them. Keep every '
        'number, date, place name, outbreak reference and the words "at least" exactly as they are. Do not add '
        'facts. Never use the words hidden, covered up, undetected, missed or first.')
MAPPING = {'prompt': 'prompt', 'completion': 'answer'}
JOB = {'max_rows': 300}
RECIPES = {'recipes': {'prompt_rephrase': True, 'deduplication': False, 'reasoning_traces': False}}
BRAND = {'blueprint': KEEP, 'hallucination_mitigation': False}
ASK = dict(column_mapping=MAPPING, job_specification=JOB, recipe_specification=RECIPES, brand_controls=BRAND)
NUMBER = re.compile(r'\d[\d,]*(?:\.\d+)?')


def key():
    k = os.environ.get('ADAPTION_API_KEY')
    if k:
        return k
    path = os.path.join(HERE, '..', '..', 'cache', 'secrets.env')
    if os.path.exists(path):
        for line in open(path):
            if line.startswith('ADAPTION_API_KEY='):
                return line.split('=', 1)[1].strip()
    sys.exit('No ADAPTION_API_KEY in the environment or in ../cache/secrets.env.')


def wait_for_rows(client, dataset_id):
    while True:
        status = client.datasets.get_status(dataset_id)
        if getattr(status, 'status', None) == 'failed':
            sys.exit('Adaption could not read the file.')
        if status.row_count is not None:
            return status.row_count
        time.sleep(2)


def numbers_kept(adapted_path):
    """How many adapted answers still hold every number of the answer the code wrote. Rows are matched by question."""
    ours = {r['prompt']: r['answer'] for r in csv.DictReader(open(SET))}
    theirs = [r for r in csv.DictReader(open(adapted_path)) if r.get('prompt') in ours]
    column = next((c for c in ('enhanced_completion', 'adapted_completion', 'completion') if theirs and c in theirs[0]), None)
    if not column:
        return {'rows_sent': len(ours), 'rows_back': len(theirs), 'answer_column': None, 'checked': 0, 'kept_every_number': None}
    kept = sum(all(n in r[column] for n in NUMBER.findall(ours[r['prompt']])) for r in theirs)
    said_yes = [r for r in theirs if ours[r['prompt']].startswith('Yes')]
    turned = sum(bool(re.search(r'does not appear|no record|not (?:been )?(?:listed|recorded|found)', r[column][:400], re.I)) for r in said_yes)
    return {'rows_sent': len(ours), 'rows_back': len(theirs), 'answer_column': column, 'checked': len(theirs),
            'kept_every_number': kept, 'answers_that_said_yes': len(said_yes), 'of_those_now_saying_it_is_not_there': turned}


def main():
    from adaption import Adaption
    client = Adaption(api_key=key())
    grounded = '--grounded' in sys.argv
    name = 'grounded' if grounded else 'plain'
    path = SET
    if grounded:   # the same set, with each answer's facts also given as context, and Adaption's hallucination guard on
        rows = list(csv.DictReader(open(SET)))
        path = os.path.join(os.path.dirname(SET), 'ask_set_grounded.csv')
        with open(path, 'w', newline='') as fh:
            wr = csv.DictWriter(fh, fieldnames=['kind', 'prompt', 'answer', 'facts'])
            wr.writeheader()
            wr.writerows(dict(r, facts=r['answer']) for r in rows)
        ASK['column_mapping'] = dict(MAPPING, context=['facts'])
        ASK['brand_controls'] = {'blueprint': KEEP + ' Answer only from the context given.', 'hallucination_mitigation': True, 'length': 'concise'}
    upload = client.datasets.upload_file(path)
    rows = wait_for_rows(client, upload.dataset_id)
    ASK['job_specification'] = {'max_rows': rows}
    estimate = client.datasets.adapt(upload.dataset_id, estimate=True, **ASK)
    print('Rows read by Adaption:', rows)
    print('Estimate:', estimate)
    if '--go' not in sys.argv:
        print('Nothing was started. Add --go to run the job.')
        return
    client.datasets.adapt(upload.dataset_id, **ASK)
    client.datasets.wait_for_completion(upload.dataset_id, timeout=3600)
    os.makedirs(OUT, exist_ok=True)
    adapted = os.path.join(OUT, 'ask_set_adapted_%s.csv' % name)
    client.datasets.download(upload.dataset_id, file_format='csv').write_to_file(adapted)
    quality = None
    for _ in range(90):
        evaluation = client.datasets.get_evaluation(upload.dataset_id)
        if getattr(evaluation, 'status', None) in ('succeeded', 'failed', 'skipped'):
            if getattr(evaluation, 'quality', None) is not None:
                quality = evaluation.quality.model_dump(exclude_none=True)
            break
        time.sleep(10)
    receipt = {'run': name, 'dataset_id': upload.dataset_id, 'job': dict(ASK['job_specification'], **RECIPES['recipes']),
               'instruction_given': ASK['brand_controls']['blueprint'], 'hallucination_mitigation': ASK['brand_controls']['hallucination_mitigation'], 'adaption_quality': quality, 'our_check': numbers_kept(adapted)}
    json.dump(receipt, open(os.path.join(OUT, 'receipt_%s.json' % name), 'w'), indent=1)
    print(json.dumps(receipt, indent=1))


if __name__ == '__main__':
    main()
