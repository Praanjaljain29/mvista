"""
Registration helper for the experimental SmolVLM2 provider.

Registers the provider under 'smolvlm2_experimental' only when it is
explicitly enabled via settings (SMOLVLM2_ENABLED=true and an adapter
path). It is never registered as the default video understanding
provider, and any registration failure is logged and swallowed so
application startup is unaffected.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def register_smolvlm2(registry, settings=None) -> None:
    """Optionally register the experimental SmolVLM2 provider.

    Returns early unless both smolvlm2_enabled and smolvlm2_adapter_path
    are set. All exceptions are logged and swallowed.
    """
    try:
        if settings is None:
            return
        if not getattr(settings, "smolvlm2_enabled", False):
            return
        adapter_path = getattr(settings, "smolvlm2_adapter_path", "")
        if not adapter_path:
            logger.info(
                "SmolVLM2 experimental provider not registered: "
                "SMOLVLM2_ADAPTER_PATH is not set"
            )
            return

        from app.providers.implementations.smolvlm2_provider import SmolVLM2Provider

        provider = SmolVLM2Provider(settings=settings)
        registry.register("smolvlm2_experimental", provider)
        logger.info(
            "Registered SmolVLM2 experimental provider "
            "(SmolVLM2 — Experimental / Partial LoRA)"
        )
    except Exception:  # pylint: disable=broad-except
        # Never let the optional provider break application startup.
        logger.exception("Failed to register SmolVLM2 experimental provider")
