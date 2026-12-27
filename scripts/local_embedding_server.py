"""Local OpenAI-compatible embedding server for AutoLearning.

Wraps a local sentence-transformers model (default: the cached BGE small
Chinese model) behind ``POST /v1/embeddings`` so AutoLearning knowledge bases and
RAG run fully offline without an embedding API key.

Run with any Python that has ``sentence-transformers`` installed::

    python scripts/local_embedding_server.py --port 8011
"""

from __future__ import annotations

import argparse
import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

DEFAULT_MODEL = "BAAI/bge-small-zh-v1.5"
MODEL_NAME = os.environ.get("LOCAL_EMBEDDING_MODEL", DEFAULT_MODEL)
_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        _model = SentenceTransformer(MODEL_NAME)
    return _model


class EmbeddingRequest(BaseModel):
    input: str | list[str]
    model: str | None = None
    dimensions: int | None = None
    encoding_format: str | None = None


app = FastAPI(title="AutoLearning Local Embedding")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": MODEL_NAME}


@app.post("/v1/embeddings")
def create_embeddings(req: EmbeddingRequest) -> dict:
    texts = [req.input] if isinstance(req.input, str) else list(req.input)
    if not texts:
        texts = [""]
    vectors = _get_model().encode(texts, normalize_embeddings=True, show_progress_bar=False)
    data = []
    for index, vec in enumerate(vectors):
        values = [float(x) for x in vec]
        if req.dimensions and 0 < req.dimensions < len(values):
            values = values[: req.dimensions]
            norm = sum(v * v for v in values) ** 0.5 or 1.0
            values = [v / norm for v in values]
        data.append({"object": "embedding", "index": index, "embedding": values})
    tokens = sum(max(1, len(text) // 2) for text in texts)
    return {
        "object": "list",
        "data": data,
        "model": MODEL_NAME,
        "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
    }


def main() -> None:
    global MODEL_NAME
    parser = argparse.ArgumentParser(description="Local OpenAI-compatible embedding server")
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--host", default=os.environ.get("LOCAL_EMBEDDING_HOST", "127.0.0.1"))
    parser.add_argument(
        "--port", type=int, default=int(os.environ.get("LOCAL_EMBEDDING_PORT", "8011"))
    )
    args = parser.parse_args()
    MODEL_NAME = args.model
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
