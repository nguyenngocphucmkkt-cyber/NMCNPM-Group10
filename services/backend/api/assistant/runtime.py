"""Per-turn limits and optional metadata-only telemetry (no message/image content)."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
import json
import logging
import os
from time import monotonic


_current = ContextVar("photo_harness_turn", default=None)
log = logging.getLogger("photo_harness")


def emit(event, **fields):
    if os.environ.get("HARNESS_TELEMETRY", "0") == "1":
        turn = _current.get()
        log.info(json.dumps({"event": event, "requestId": turn.request_id if turn else None,
                             **fields}, ensure_ascii=False))


@dataclass
class TurnBudget:
    request_id: str
    max_model_calls: int = 3  # intent + one transient retry + description translation
    max_tool_calls: int = 2  # recall + optional new search
    timeout_seconds: float = 90
    started: float = field(default_factory=monotonic)
    model_calls: int = 0
    tool_calls: int = 0

    def remaining(self):
        return max(0, self.timeout_seconds - (monotonic() - self.started))

    def consume(self, kind):
        from api.integrations.llm.gateway import LlmError
        if self.remaining() <= 0:
            raise LlmError("TURN_TIMEOUT", "Lượt xử lý đã quá thời gian cho phép.", True)
        name = f"{kind}_calls"
        value = getattr(self, name) + 1
        if value > getattr(self, f"max_{kind}_calls"):
            raise LlmError("TURN_BUDGET_EXCEEDED", "Lượt xử lý đã đạt giới hạn số bước.")
        setattr(self, name, value)


def consume(kind):
    turn = _current.get()
    if turn:
        turn.consume(kind)


def timeout(default):
    turn = _current.get()
    return min(default, turn.remaining()) if turn else default


def check_deadline():
    turn = _current.get()
    if turn and turn.remaining() <= 0:
        from api.integrations.llm.gateway import LlmError
        raise LlmError("TURN_TIMEOUT", "Lượt xử lý đã quá thời gian cho phép.", True)


@contextmanager
def span(stage):
    start = monotonic()
    status = "OK"
    try:
        yield
    except Exception as error:
        status = getattr(error, "code", "ERROR")
        raise
    finally:
        emit("stage", stage=stage, durationMs=round((monotonic()-start)*1000, 2), status=status)


@contextmanager
def turn_scope(request_id):
    budget = TurnBudget(str(request_id))
    token = _current.set(budget)
    try:
        with span("turn"):
            yield budget
    finally:
        emit("turn_budget", modelCalls=budget.model_calls, toolCalls=budget.tool_calls)
        _current.reset(token)
