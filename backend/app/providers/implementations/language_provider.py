"""
Qwen Language Model Provider — backed by Qwen/Qwen2.5-0.5B-Instruct.

Lazy-loads the model on first use with torch_dtype=float32 on CPU.
Returns NOT_CONFIGURED if model_id is empty; ERROR if loading fails.
Never raises at startup.
"""

from __future__ import annotations

from app.providers.base import LanguageModelProvider, ProviderStatus

# System prompt used for all conversations
_SYSTEM_PROMPT = (
    "You are VISTA, a helpful video analysis assistant. "
    "Answer questions strictly based on the provided evidence from the video. "
    "If the evidence does not support an answer, say so clearly and do not speculate."
)


class QwenLanguageProvider(LanguageModelProvider):
    """Language model provider using Qwen2.5-0.5B-Instruct (Exp 12)."""

    def __init__(self, settings) -> None:
        self._settings = settings
        self._model = None
        self._tokenizer = None

    def _load(self) -> None:
        """Lazy-load Qwen model and tokenizer on CPU."""
        if self._model is not None:
            return
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        model_id = self._settings.qwen_model_id
        self._tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        self._model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float32,
            device_map="cpu",
            trust_remote_code=True,
        )
        self._model.eval()

    def get_status(self) -> ProviderStatus:
        if not self._settings.qwen_model_id:
            return ProviderStatus.NOT_CONFIGURED
        try:
            self._load()
            return ProviderStatus.CONFIGURED
        except Exception:
            return ProviderStatus.ERROR

    def _run_chat(self, messages: list[dict], max_new_tokens: int = 512) -> str:
        """Apply chat template, generate, and decode the response."""
        import torch

        self._load()
        text = self._tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self._tokenizer(text, return_tensors="pt")
        with torch.no_grad():
            output_ids = self._model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
            )
        # Decode only the newly generated tokens
        new_ids = output_ids[0][inputs["input_ids"].shape[1]:]
        response: str = self._tokenizer.decode(new_ids, skip_special_tokens=True)
        return response.strip()

    def generate(self, prompt: str, context: dict) -> str:
        """Generate a response given a prompt and optional chat history.

        Args:
            prompt: The latest user message.
            context: Dict optionally containing 'history': list[{role, content}].

        Returns:
            Generated text string.
        """
        history: list[dict] = context.get("history", [])
        messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        return self._run_chat(messages)

    def generate_summary(self, context_text: str, video_title: str) -> str:
        """Generate a concise video-level summary from aggregated caption text.

        Args:
            context_text: Concatenated captions / descriptions for the video.
            video_title: Title of the video (used as context hint).

        Returns:
            Summary string.
        """
        messages = [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Video title: {video_title}\n\n"
                    f"Frame captions and segment descriptions:\n{context_text}\n\n"
                    "Write a concise factual summary of this video based solely on "
                    "the information above. Do not add any detail not present in the captions."
                ),
            },
        ]
        return self._run_chat(messages, max_new_tokens=256)

    def answer_question(
        self, question: str, evidence_text: str, history: list[dict]
    ) -> str:
        """Answer a question grounded in retrieved evidence.

        Args:
            question: The user's question.
            evidence_text: Ranked retrieved segments concatenated into a block.
            history: Prior conversation turns as list[{role, content}].

        Returns:
            Grounded answer, or an abstention message if evidence is insufficient.
        """
        messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
        messages.extend(history)
        messages.append(
            {
                "role": "user",
                "content": (
                    f"Evidence from the video:\n{evidence_text}\n\n"
                    f"Question: {question}\n\n"
                    "Answer based strictly on the evidence above. "
                    "If the evidence does not contain enough information to answer, "
                    "respond with: 'I cannot find sufficient evidence in this video to answer that question.'"
                ),
            }
        )
        return self._run_chat(messages, max_new_tokens=512)
