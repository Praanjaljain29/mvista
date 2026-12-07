"""
download_models.py — One-time model downloader for VISTA v2.

Run this ONCE with an internet connection to cache all HuggingFace models locally.
After this script completes, the system runs fully offline (TRANSFORMERS_OFFLINE=1).

Usage:
    cd backend
    python scripts/download_models.py
"""

import sys

MODELS = [
    ("BLIP captioning",      "Salesforce/blip-image-captioning-base",     "auto"),
    ("Qwen language model",  "Qwen/Qwen2.5-0.5B-Instruct",               "auto"),
    ("MiniLM embeddings",    "sentence-transformers/all-MiniLM-L6-v2",    "sentence-transformers"),
]


def download_transformers_model(name: str, model_id: str) -> None:
    print(f"\n[{name}] Downloading {model_id} ...")
    try:
        from transformers import AutoTokenizer, AutoModel, AutoProcessor
        try:
            AutoTokenizer.from_pretrained(model_id)
        except Exception:
            pass
        try:
            AutoProcessor.from_pretrained(model_id)
        except Exception:
            pass
        AutoModel.from_pretrained(model_id)
        print(f"[{name}] ✓ Cached successfully")
    except Exception as exc:
        print(f"[{name}] ✗ Failed: {exc}")
        sys.exit(1)


def download_sentence_transformer(name: str, model_id: str) -> None:
    print(f"\n[{name}] Downloading {model_id} ...")
    try:
        from sentence_transformers import SentenceTransformer
        SentenceTransformer(model_id)
        print(f"[{name}] ✓ Cached successfully")
    except Exception as exc:
        print(f"[{name}] ✗ Failed: {exc}")
        sys.exit(1)


def main():
    print("=" * 60)
    print("VISTA v2 — Model Downloader")
    print("=" * 60)
    print("This will download ~1.6 GB of models to your HuggingFace cache.")
    print("After this, set TRANSFORMERS_OFFLINE=1 in backend/.env to")
    print("prevent any future downloads.\n")

    for name, model_id, source in MODELS:
        if source == "sentence-transformers":
            download_sentence_transformer(name, model_id)
        else:
            download_transformers_model(name, model_id)

    print("\n" + "=" * 60)
    print("✓ All models cached. You can now run VISTA v2 fully offline.")
    print("Make sure your backend/.env contains:")
    print("  TRANSFORMERS_OFFLINE=1")
    print("  HF_HUB_OFFLINE=1")
    print("=" * 60)


if __name__ == "__main__":
    main()
