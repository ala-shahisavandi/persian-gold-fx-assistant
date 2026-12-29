from src.retrieval.phase0_kb import normalize, run


def test_persian_normalization():
    assert normalize('كیف\u200cپول يورو؟') == 'کیف پول یورو'


def test_qdrant_reopen_and_search():
    result = run()
    assert result['top1_correct'] == 4
    for row in result['results']:
        assert len(row['hits']) == 2
        for hit in row['hits']:
            assert hit['source_id'] == 'synthetic_demo'
            assert hit['is_live'] is False
