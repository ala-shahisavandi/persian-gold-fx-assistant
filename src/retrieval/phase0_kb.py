"""Phase 0: isolated synthetic retrieval experiment, not a live source."""
import argparse
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

DOCS = {
    'gold': 'عیار طلا نشان دهنده میزان خلوص آن است.',
    'fx': 'نرخ ارز نسبت ارزش دو واحد پول را بیان می کند.',
    'fee': 'اجرت ساخت هزینه کار سازنده زیورآلات است.',
    'time': 'زمان ثبت قیمت برای بررسی تازگی داده اهمیت دارد.',
}
QUESTIONS = {
    'gold': 'خلوص طلا را با چه معیاری می سنجند؟',
    'fx': 'نرخ ارز چه نسبتی را نشان می دهد؟',
    'fee': 'هزینه ساخت زیورآلات چیست؟',
    'time': 'برای بررسی تازگی قیمت چه زمانی مهم است؟',
}


def normalize(text: str) -> str:
    return ' '.join(re.findall(r'\w+', text.translate(str.maketrans('يك', 'یک'))))


def encode(semantic: bool, offline: bool) -> tuple[dict, list]:
    """Encode documents first, then questions, keeping the same order."""
    texts = [normalize(t) for t in (*DOCS.values(), *QUESTIONS.values())]
    if not semantic:
        vocab = sorted(set(' '.join(texts[:len(DOCS)]).split()))
        return {'model': 'binary-word-presence-v1', 'vocabulary': vocab}, [
            [float(word in text.split()) for word in vocab] for text in texts]

    import numpy as np
    import onnxruntime as ort
    from huggingface_hub import hf_hub_download
    from tokenizers import Tokenizer

    repo = 'Xenova/multilingual-e5-small'
    filename = 'onnx/model_quantized.onnx'
    path = Path(hf_hub_download(repo, filename, local_files_only=offline))
    revision = path.parents[1].name
    tokenizer = Tokenizer.from_file(hf_hub_download(
        repo, 'tokenizer.json', revision=revision, local_files_only=offline))
    # Short fixtures only: reject oversized input instead of silently truncating.
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(str(path), options, providers=['CPUExecutionProvider'])
    vectors = []
    for i, text in enumerate(texts):
        tokens = tokenizer.encode(('passage: ' if i < len(DOCS) else 'query: ') + text)
        if len(tokens.ids) > 128:
            raise ValueError('Phase 0 fixture exceeds the 128-token limit')
        fields = {'input_ids': tokens.ids, 'attention_mask': tokens.attention_mask,
                  'token_type_ids': tokens.type_ids}
        feed = {x.name: np.array([fields[x.name]], dtype=np.int64) for x in session.get_inputs()}
        hidden = session.run(None, feed)[0][0]
        vector = np.average(hidden, axis=0, weights=tokens.attention_mask)
        vectors.append((vector / np.linalg.norm(vector)).tolist())
    return {'model': repo, 'revision': revision, 'file': filename}, vectors


def run(semantic: bool = False, offline: bool = False) -> dict:
    """Write, close, reopen and query a disposable local collection."""
    from qdrant_client import QdrantClient, models

    model, vectors = encode(semantic, offline)
    size = len(vectors[0])
    name = 'synthetic_e5' if semantic else 'synthetic_lexical'
    rows = []
    with TemporaryDirectory() as directory:
        client = QdrantClient(path=directory)
        try:
            client.create_collection(name, vectors_config=models.VectorParams(
                size=size, distance=models.Distance.COSINE))
            client.upsert(name, points=[models.PointStruct(
                id=i, vector=vectors[i], payload={'source_id': 'synthetic_demo',
                'chunk_id': key, 'text': text, 'is_live': False})
                for i, (key, text) in enumerate(DOCS.items())], wait=True)
        finally:
            client.close()
        client = QdrantClient(path=directory)
        try:
            for i, (expected, question) in enumerate(QUESTIONS.items(), len(DOCS)):
                hits = client.query_points(name, query=vectors[i], limit=2, with_payload=True).points
                rows.append({'query': question, 'expected': expected,
                             'hits': [dict(h.payload, score=h.score) for h in hits]})
        finally:
            client.close()
    return {'synthetic': True, 'collection': name, 'distance': 'Cosine', 'size': size,
            **model, 'documents': DOCS, 'results': rows,
            'top1_correct': sum(r['hits'][0]['chunk_id'] == r['expected'] for r in rows)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--semantic', action='store_true')
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    report = run(args.semantic, args.offline)
    output = Path('reports') / ('phase-0-' + report['collection'] + '.json')
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(output, 'Top-1:', report['top1_correct'], '/', len(QUESTIONS))
