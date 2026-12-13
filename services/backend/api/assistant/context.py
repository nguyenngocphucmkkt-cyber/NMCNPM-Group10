from api.integrations.llm.models import ContextMessage, IntentContext, ParsedIntent
from api.integrations.llm.gateway import LlmError
from .domain import AssistantError
from .runtime import emit, timeout


class LlmIntentParser:
    def __init__(self, gateway):
        self.gateway = gateway

    def parse(self, context):
        for attempt in range(2):
            try:
                value = self.gateway.parseIntent(context)
                break
            except LlmError as error:
                if attempt or not error.retryable or error.code not in {
                    "LLM_TIMEOUT", "LLM_UNAVAILABLE", "LLM_PROVIDER_ERROR"
                } or timeout(90) < 5:
                    raise
                emit("intent_retry", code=error.code)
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

    def build(self, state, text, recent_messages, *, memory=None):
        context = IntentContext(state=state.model_copy(deep=True), text=text)
        if memory is not None:
            context.state.albumName = memory.album_name
        if self.counter.count(context.model_dump_json()) > self.max_tokens:
            raise AssistantError("CONTEXT_TOO_LARGE", "Hãy rút gọn câu mới hoặc phạm vi đang chọn.", 422)
        # Structured checkpoints preserve older results without summarising untrusted prose.
        # Reserve half of the available space for recent dialogue.
        if memory is not None:
            base_size = self.counter.count(context.model_dump_json())
            for checkpoint in memory.retrieve(text):
                candidate = context.model_copy(update={"historyCheckpoints": [*context.historyCheckpoints, checkpoint]})
                if self.counter.count(candidate.model_dump_json()) <= (base_size + self.max_tokens) // 2:
                    context = candidate
        groups = []
        for message in recent_messages[-self.max_messages:] if self.max_messages else []:
            if groups and message.get("requestId") and groups[-1][-1].get("requestId") == message["requestId"]:
                groups[-1].append(message)
            else:
                groups.append([message])
        for group in reversed(groups):
            # A budget boundary must not leave an answer without its user question.
            if group[0].get("requestId") and group[0]["role"] != "user":
                continue
            items = [ContextMessage(role=message["role"], content=message["content"]) for message in group]
            candidate = context.model_copy(update={"recentMessages": [*items, *context.recentMessages]})
            if self.counter.count(candidate.model_dump_json()) > self.max_tokens:
                break
            context = candidate
        return context
