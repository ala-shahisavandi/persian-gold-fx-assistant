from copy import deepcopy
import pytest
from src.evaluation.integrated import evaluate, inputs, GROUPS


def test_matrix():
    args = inputs()
    before = deepcopy(args)
    rows = evaluate(*args)
    assert args == before
    assert len(rows) == len({(r['group'], r['method'], r['case_id']) for r in rows}) == 48
    for row in rows:
        assert row['group'] in GROUPS
        forbidden = '::struct::' if row['group'] == 'fixed_size_overlap' else '::fixed::'
        assert forbidden not in row['ranked'] + row['gold']
        if row['case_id'] == 'mix-01':
            assert len(row['gold'].split('|')) == 3
        if row['scope'] != 'general':
            assert row['gold'].startswith('phase25-demo:')


@pytest.mark.parametrize('mutation', ['live', 'duplicate', 'stale', 'scope', 'missing', 'permission'])
def test_reject(mutation):
    base, pdf, cases = inputs()
    if mutation == 'live':
        pdf[0]['is_live'] = True
    elif mutation == 'duplicate':
        base[0]['chunk_id'] = pdf[0]['chunk_id']
    elif mutation == 'stale':
        cases[0]['gold_chunk_ids'].append('unknown')
    elif mutation == 'scope':
        cases[0]['scope'] = 'pdf-only'
    elif mutation == 'missing':
        cases[0]['gold_chunk_ids'] = [base[0]['chunk_id']]
    else:
        base[0]['permission_status'] = 'unknown'
    with pytest.raises(ValueError):
        evaluate(base, pdf, cases)
