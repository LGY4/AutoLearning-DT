"""Local OpenAI-compatible speech-to-text server for AutoLearning.

Wraps faster-whisper behind ``POST /v1/audio/transcriptions`` so the voice
input (composer microphone) works fully offline without an STT API key.

Pre-download the model once (through the configured Hugging Face mirror)::

    $env:HF_ENDPOINT = "https://hf-mirror.com"
    python -c "from huggingface_hub import snapshot_download; snapshot_download('Systran/faster-whisper-small')"

Then run::

    python scripts/local_stt_server.py --model small --port 8012
"""

from __future__ import annotations

import argparse
import io
import os

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import uvicorn
from fastapi import FastAPI, File, Form, UploadFile

DEFAULT_MODEL = "small"
MODEL_NAME = os.environ.get("LOCAL_STT_MODEL", DEFAULT_MODEL)
DEVICE = os.environ.get("LOCAL_STT_DEVICE", "cpu")
COMPUTE_TYPE = os.environ.get("LOCAL_STT_COMPUTE_TYPE", "int8")
_model = None


def _get_model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel

        _model = WhisperModel(MODEL_NAME, device=DEVICE, compute_type=COMPUTE_TYPE)
    return _model


app = FastAPI(title="AutoLearning Local STT")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": MODEL_NAME}


def _clean_language(value: str | None) -> str | None:
    text = (value or "").strip().lower()
    if not text or text in {"auto", "none", "unknown"}:
        return None
    return text


@app.post("/v1/audio/transcriptions")
async def transcribe(
    file: UploadFile = File(...),
    model: str = Form(default=""),
    language: str = Form(default=""),
    response_format: str = Form(default="json"),
    prompt: str = Form(default=""),
    temperature: str = Form(default=""),
) -> dict:
    audio = await file.read()
    if not audio:
        return {"text": ""}
    lang = _clean_language(language)
    effective_prompt = prompt or os.environ.get(
        "LOCAL_STT_DEFAULT_PROMPT", "以下是普通话的句子，请使用简体中文转写。"
    )
    segments_iter, info = _get_model().transcribe(
        io.BytesIO(audio),
        language=lang,
        beam_size=5,
        initial_prompt=effective_prompt,
        condition_on_previous_text=False,
    )
    segments = []
    texts = []
    for index, seg in enumerate(segments_iter):
        text = (seg.text or "").strip()
        texts.append(text)
        segments.append(
            {
                "id": index,
                "seek": 0,
                "start": float(seg.start),
                "end": float(seg.end),
                "text": text,
                "tokens": [],
                "temperature": 0.0,
                "avg_logprob": float(getattr(seg, "avg_logprob", 0.0) or 0.0),
                "compression_ratio": float(getattr(seg, "compression_ratio", 0.0) or 0.0),
                "no_speech_prob": float(getattr(seg, "no_speech_prob", 0.0) or 0.0),
            }
        )
    full_text = "".join(texts).strip()
    if response_format == "text":
        return {"text": full_text}
    return {
        "task": "transcribe",
        "language": getattr(info, "language", lang or ""),
        "duration": float(getattr(info, "duration", 0.0) or 0.0),
        "text": full_text,
        "segments": segments,
    }


def main() -> None:
    global MODEL_NAME
    parser = argparse.ArgumentParser(description="Local OpenAI-compatible STT server")
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--host", default=os.environ.get("LOCAL_STT_HOST", "127.0.0.1"))
    parser.add_argument(
        "--port", type=int, default=int(os.environ.get("LOCAL_STT_PORT", "8012"))
    )
    args = parser.parse_args()
    MODEL_NAME = args.model
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
