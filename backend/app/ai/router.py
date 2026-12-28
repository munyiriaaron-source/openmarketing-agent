"""Provider-independent AI Router managing Anthropic, OpenAI-compatible, Local LLM, and Simulated AI."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.ai.anthropic_adapter import AnthropicAIProvider
from app.ai.base import AIProvider, AIResult
from app.ai.openai_adapter import LocalLLMProvider, OpenAICompatibleProvider
from app.ai.simulated_adapter import SimulatedAIProvider
from app.core.config import get_settings


class AIRouter:
    """Routes structured AI generation requests to the selected configured provider."""

    def __init__(self):
        settings = get_settings()
        self.providers: Dict[str, AIProvider] = {
            "anthropic": AnthropicAIProvider(
                api_key=settings.anthropic_api_key,
                model=settings.anthropic_model,
            ),
            "openai": OpenAICompatibleProvider(
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
                model=settings.openai_model,
            ),
            "local": LocalLLMProvider(
                base_url=settings.local_llm_base_url,
                model=settings.local_llm_model,
            ),
            "simulated": SimulatedAIProvider(),
        }
        self.default_preference = settings.default_ai_provider

    def status(self) -> List[Dict[str, Any]]:
        """Report honest configuration status for every AI provider."""
        notes = {
            "anthropic": "Requires ANTHROPIC_API_KEY in .env",
            "openai": "Requires OPENAI_API_KEY (and optional OPENAI_BASE_URL) in .env",
            "local": "Requires running Ollama or OpenAI-compatible local server at LOCAL_LLM_BASE_URL",
            "simulated": "Built-in offline deterministic engine for free development and testing",
        }
        return [
            {
                "provider": name,
                "model": adapter.model,
                "configured": adapter.is_configured(),
                "is_simulated": name == "simulated",
                "note": notes.get(name, ""),
            }
            for name, adapter in self.providers.items()
        ]

    def resolve(self, requested: Optional[str] = None) -> AIProvider:
        pref = (requested or self.default_preference or "auto").lower()
        if pref == "auto":
            for candidate in ("anthropic", "openai", "local", "simulated"):
                if self.providers[candidate].is_configured():
                    return self.providers[candidate]
            return self.providers["simulated"]

        if pref not in self.providers:
            raise ValueError(f"Unsupported AI provider '{pref}'. Valid options: auto, simulated, anthropic, openai, local.")

        provider = self.providers[pref]
        if not provider.is_configured():
            raise RuntimeError(
                f"AI provider '{pref}' is not configured. Add its credentials in .env or select 'auto' / 'simulated'."
            )
        return provider

    def generate(
        self,
        *,
        task_kind: str,
        system_prompt: str,
        task_instruction: str,
        context: Dict[str, Any],
        untrusted_text: Optional[str] = None,
        provider_override: Optional[str] = None,
    ) -> AIResult:
        provider = self.resolve(provider_override)
        return provider.generate_structured(
            task_kind=task_kind,
            system_prompt=system_prompt,
            task_instruction=task_instruction,
            context=context,
            untrusted_text=untrusted_text,
        )


_router: Optional[AIRouter] = None


def get_ai_router() -> AIRouter:
    global _router
    if _router is None:
        _router = AIRouter()
    return _router
