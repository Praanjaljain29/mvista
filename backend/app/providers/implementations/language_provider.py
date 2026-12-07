"""
Qwen Language Model Provider — loads from local project path, zero HuggingFace hub calls.
"""

from __future__ import annotations

from pathlib import Path

from app.providers.base import LanguageModelProvider, ProviderStatus

_SYSTEM_PROMPT = (
    "You are VISTA, a helpful video analysis assistant. "
    "Answer questions strictly based on the provided evidence from the video. "
    "If the evidence does not support an answer, say so clearly and do not speculate."
)


class QwenLanguageProvider(LanguageModelProvider):

    def __init__(self, settings) -> None:
        self._settings = settings
        self._model = None
        self._tokenizer = None

    @property
    def _model_path(self) -> Path:
        return Path(self._settings.vista_models_dir) / "models" / "qwen"

    def _load(self) -> None:
        if self._model is not None:
            return
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        path = str(self._model_path)
        self._tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=True)
        self._model = AutoModelForCausalLM.from_pretrained(
            path,
            torch_dtype=torch.float32,
            device_map="cpu",
            local_files_only=True,
            trust_remote_code=True,
        )
        self._model.eval()

    def get_status(self) -> ProviderStatus:
        if not self._model_path.exists():
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def _run_chat(self, messages: list[dict], max_new_tokens: int = 512) -> str:
        import torch
        self._load()
        text = self._tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self._tokenizer(text, return_tensors="pt")
        with torch.no_grad():
            output_ids = self._model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        new_ids = output_ids[0][inputs["input_ids"].shape[1]:]
        return self._tokenizer.decode(new_ids, skip_special_tokens=True).strip()

    def generate(self, prompt: str, context: dict) -> str:
        history: list[dict] = context.get("history", [])
        messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        return self._run_chat(messages)

    def generate_summary(self, context_text: str, video_title: str) -> str:
        messages = [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": (
                f"Video title: {video_title}\n\nFrame captions:\n{context_text}\n\n"
                "Write a concise factual summary of this video based solely on the captions above."
            )},
        ]
        return self._run_chat(messages, max_new_tokens=256)

    def answer_question(self, question: str, evidence_text: str, history: list[dict]) -> str:
        messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append({"role": "user", "content": (
            f"Evidence from the video:\n{evidence_text}\n\n"
            f"Question: {question}\n\n"
            "Answer based strictly on the evidence. If insufficient, say so."
        )})
        return self._run_chat(messages, max_new_tokens=512)
