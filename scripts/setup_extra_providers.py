"""Configure optional local providers for AutoLearning:
- TTS: Microsoft Edge (free) profile with a Chinese voice
- STT: local faster-whisper server (http://127.0.0.1:8012/v1)
- LlamaIndex reranker: local BAAI/bge-reranker-base cross-encoder

Run from the project root with the project venv:
    .venv/Scripts/python.exe scripts/setup_extra_providers.py
"""

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("DEEPTUTOR_HOME", str(ROOT))

from deeptutor.services.config import get_model_catalog_service  # noqa: E402


def configure_tts() -> None:
    def update(catalog: dict) -> None:
        service = catalog["services"]["tts"]
        profile = {
            "id": "tts-profile-edge",
            "name": "Edge TTS (free)",
            "binding": "edge",
            "base_url": "",
            "api_key": "",
            "api_version": None,
            "extra_headers": {},
            "models": [
                {
                    "id": "tts-model-edge-zh",
                    "name": "edge-tts",
                    "model": "edge-tts",
                    "voice": "zh-CN-XiaoxiaoNeural",
                    "response_format": "mp3",
                    "speed": 1.0,
                }
            ],
        }
        profiles = [p for p in service.get("profiles", []) if p.get("id") != profile["id"]]
        profiles.append(profile)
        service["profiles"] = profiles
        service["active_profile_id"] = profile["id"]
        service["active_model_id"] = "tts-model-edge-zh"

    get_model_catalog_service().update(update)
    print("tts profile configured: edge / zh-CN-XiaoxiaoNeural")


def configure_reranker() -> None:
    path = ROOT / "data" / "user" / "settings" / "llamaindex.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["reranker_model"] = "BAAI/bge-reranker-base"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("llamaindex reranker_model =", data["reranker_model"])


def configure_stt() -> None:
    def update(catalog: dict) -> None:
        service = catalog["services"]["stt"]
        profile = {
            "id": "stt-profile-local-whisper",
            "name": "Local Whisper (faster-whisper)",
            "binding": "vllm",
            "base_url": "http://127.0.0.1:8012/v1",
            "api_key": "",
            "api_version": None,
            "extra_headers": {},
            "models": [
                {
                    "id": "stt-model-local-whisper",
                    "name": "small",
                    "model": "small",
                }
            ],
        }
        profiles = [p for p in service.get("profiles", []) if p.get("id") != profile["id"]]
        profiles.append(profile)
        service["profiles"] = profiles
        service["active_profile_id"] = profile["id"]
        service["active_model_id"] = "stt-model-local-whisper"

    get_model_catalog_service().update(update)
    print("stt profile configured: local whisper @ http://127.0.0.1:8012/v1")


if __name__ == "__main__":
    configure_tts()
    configure_stt()
    configure_reranker()
