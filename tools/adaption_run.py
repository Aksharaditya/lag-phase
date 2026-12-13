#!/usr/bin/env python3
"""Send data/ask_set.csv to Adaption's Adaptive Data, wait for the adapted set, and save what came back.

The question-and-answer set is made by plain code from the site's data (tools/make_ask_set.py). Adaptive Data
rephrases and grades it; the adapted set and its quality grade are written to data/adaption/.
Needs an Adaption account and its key in the environment (ADAPTION_API_KEY) or in ../cache/secrets.env.
The key is never written to the repository. The calls follow Adaption's own example for its Python SDK.

    pip install adaption
    python3 tools/adaption_run.py            # asks Adaption for the cost first and prints it
    python3 tools/adaption_run.py --go       # runs the job
"""
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SET = os.path.join(HERE, '..', 'data', 'ask_set.csv')
OUT = os.path.join(HERE, '..', 'data', 'adaption')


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


def main():
    from adaption import Adaption
    client = Adaption(api_key=key())
    upload = client.datasets.upload_file(SET)
    while client.datasets.get_status(upload.dataset_id).row_count is None:
        time.sleep(2)
    job = client.datasets.run(upload.dataset_id, column_mapping={'prompt': 'prompt', 'completion': 'answer'},
                              job_specification={'max_rows': 300})
    print('Estimated: about %s minutes, %s credits' % (job.estimated_minutes, job.estimated_credits_consumed))
    if '--go' not in sys.argv:
        print('Nothing was run past the estimate. Add --go to wait for the adapted set.')
        return
    client.datasets.wait_for_completion(upload.dataset_id, timeout=3600)
    dataset = client.datasets.get(upload.dataset_id)
    os.makedirs(OUT, exist_ok=True)
    summary = dataset.evaluation_summary
    receipt = {'dataset_id': upload.dataset_id, 'rows_sent': sum(1 for _ in open(SET)) - 1,
               'grade_before': getattr(summary, 'grade_before', None), 'grade_after': getattr(summary, 'grade_after', None),
               'improvement_percent': getattr(summary, 'improvement_percent', None)}
    json.dump(receipt, open(os.path.join(OUT, 'receipt.json'), 'w'), indent=1)
    urllib.request.urlretrieve(client.datasets.download(upload.dataset_id), os.path.join(OUT, 'ask_set_adapted.csv'))
    print(receipt)


if __name__ == '__main__':
    main()
