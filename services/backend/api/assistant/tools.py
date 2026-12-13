from copy import deepcopy

from .domain import AssistantError
from .ports import SearchResult
from .runtime import consume, span


class ToolGateway:
    def __init__(self, search, *, allowed_tools=frozenset({"search"})):
        self.search = search
        self.allowed_tools = frozenset(allowed_tools)

    def invoke(self, tool, owner_id, args, *, permit):
        if tool not in self.allowed_tools or tool != "search":
            raise AssistantError("TOOL_NOT_ALLOWED", "Công cụ chưa được cấp phép.", 403)
        if set(args) != {"criteria"}:
            raise AssistantError("INVALID_TOOL_ARGUMENTS", "Tham số công cụ không hợp lệ.", 422)
        consume("tool")
        with span("search"):
            result = self.search.search(owner_id, deepcopy(args["criteria"]), origin="AGENT", permit=permit)
        if (not isinstance(result, SearchResult) or result.status not in {"COMPLETE", "PARTIAL", "EMPTY", "FAILED"}
                or len(result.photo_ids) > 100 or len(set(result.photo_ids)) != len(result.photo_ids)
                or (result.status in {"EMPTY", "FAILED"} and result.photo_ids)):
            raise AssistantError("SEARCH_INVALID_RESPONSE", "Kết quả tìm không hợp lệ.", 503)
        return result
