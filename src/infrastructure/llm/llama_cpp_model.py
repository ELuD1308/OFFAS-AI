"""LanguageModel adapter backed by llama.cpp (via llama-cpp-python).

Runs fully on-device, CPU-only, against a quantized GGUF model file.
No network calls are made at inference time.
"""

from src.domain.ports import LanguageModel


class LlamaCppModel(LanguageModel):
    def __init__(
        self,
        model_path: str,
        n_ctx: int = 4096,
        n_threads: int | None = None,
        temperature: float = 0.2,
    ) -> None:
        # Imported lazily so the rest of the app can be unit-tested
        # without llama-cpp-python (and its native build) installed.
        from llama_cpp import Llama

        self._temperature = temperature
        self._llm = Llama(
            model_path=model_path,
            n_ctx=n_ctx,
            n_threads=n_threads,  # None -> llama.cpp auto-detects core count
            verbose=False,
        )

    def generate(self, prompt: str, max_tokens: int) -> tuple[str, int]:
        result = self._llm(
            prompt,
            max_tokens=max_tokens,
            temperature=self._temperature,
            stop=["Customer question:", "\n\nContext:"],
        )
        text = result["choices"][0]["text"]
        tokens_generated = result["usage"]["completion_tokens"]
        return text, tokens_generated

    def stream(self, prompt: str, max_tokens: int):
        for chunk in self._llm(
            prompt,
            max_tokens=max_tokens,
            temperature=self._temperature,
            stop=["Customer question:", "\n\nContext:"],
            stream=True,
        ):
            yield chunk["choices"][0]["text"]
