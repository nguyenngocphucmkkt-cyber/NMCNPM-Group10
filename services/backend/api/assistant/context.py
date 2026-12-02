from api.integrations.llm.models import ContextMessage, IntentContext, ParsedIntent
from api.integrations.llm.gateway import LlmError
from .domain import AssistantError


class LlmIntentParser:
    def __init__(self, gateway):
        self.gateway = gateway

    def parse(self, context):
        value = self.gateway.parseIntent(context)
        if not isinstance(value, ParsedIntent):
            raise LlmError("LLM_INVALID_RESPONSE", "Ý định trả về không hợp lệ.")
        return ParsedIntent.model_validate(value.model_dump())


class ContextBuilder:
    def __init__(self, counter, *, max_tokens=4000, max_messages=10):
        if not 1 <= max_tokens <= 4000 or not 0 <= max_messages <= 10:
            raise ValueError("Context limits exceed the design")
        self.counter = counter
        self.max_tokens = max_tokens
        self.max_messages = max_messages

    def build(self, state, text, recent_messages):
        context = IntentContext(state=state.model_copy(deep=True), text=text)
        if self.counter.count(context.model_dump_json()) > self.max_tokens:
            raise AssistantError("CONTEXT_TOO_LARGE", "Hãy rút gọn câu mới hoặc phạm vi đang chọn.", 422)
        for message in reversed(recent_messages[-self.max_messages:] if self.max_messages else []):
            item = ContextMessage(role=message["role"], content=message["content"])
            candidate = context.model_copy(update={"recentMessages": [item, *context.recentMessages]})
            if self.counter.count(candidate.model_dump_json()) > self.max_tokens:
                break
            context = candidate
        return context
