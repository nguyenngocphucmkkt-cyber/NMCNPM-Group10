"""Explicit opt-in only. The unattended night session never enables this flag."""

import os

import pytest

from api.integrations.llm.gateway import OpenAIResponsesGateway
from api.integrations.llm.models import IntentContext, IntentState


@pytest.mark.skipif(not os.environ.get("OPENAI_API_KEY") or os.environ.get("RUN_LLM_LIVE_TESTS") != "1",
                    reason="Requires key and explicit RUN_LLM_LIVE_TESTS=1; no live call in night run")
def test_live_intent_and_description_translation():
    gateway = OpenAIResponsesGateway.from_env()
    try:
        intent = gateway.parseIntent(IntentContext(state=IntentState(), text="Tìm ảnh bãi biển"))
        assert intent.task == "SEARCH" and not intent.outOfScope
        translation = gateway.translateDescription("Một bãi biển lúc hoàng hôn")
        assert translation.strip()
    finally:
        gateway.close()
