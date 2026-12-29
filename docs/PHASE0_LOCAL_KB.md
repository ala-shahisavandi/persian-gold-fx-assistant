# Phase 0 – local retrieval experiment

Run from the repository root with qdrant-client installed:

    python -m pytest -q tests/test_phase0_kb.py
    python -m src.retrieval.phase0_kb

Optional CPU candidate (first run downloads public model files from Hugging Face; no query text sent):

    python -m pip install numpy onnxruntime tokenizers huggingface-hub
    python -m pip check
    python -m src.retrieval.phase0_kb --semantic
    python -m src.retrieval.phase0_kb --semantic --offline

Reports: reports/phase-0-synthetic_lexical.json and reports/phase-0-synthetic_e5.json. Local Mode replaces a Qdrant service for this experiment only. Each run closes and reopens temporary disk storage, then deletes it. No Docker deployment or durable KB is delivered here.

The default binary word baseline tests plumbing only. Candidate: https://huggingface.co/intfloat/multilingual-e5-small via https://huggingface.co/Xenova/multilingual-e5-small (quantized ONNX, masked mean pooling, normalized vectors, query/passage prefixes). Record the reported revision and installed package versions for comparisons. Four authored Persian snippets and questions are synthetic, not approved Estjt/TGJU evidence or the shared benchmark. Do not select a model based on this smoke test. Approved documents with traceable source metadata, instructor approval for any substitution, and controlled benchmark results remain required.
