"""User-facing explanations and next actions derived from verified backend state."""
from api.integrations.llm.models import CriteriaContext


def criteria_summary(criteria):
    parts = []
    if criteria.get("contentText"):
        parts.append(f'mô tả “{criteria["contentText"][:120]}”')
    if criteria.get("ocrKeyword"):
        parts.append(f'chữ “{criteria["ocrKeyword"][:80]}”')
    if criteria.get("dateFrom") or criteria.get("dateTo"):
        parts.append("thời gian " + " – ".join(str(criteria.get(key) or "không giới hạn") for key in ("dateFrom", "dateTo")))
    if criteria.get("provinceCode"):
        parts.append("địa điểm đã chọn")
    return "; ".join(parts)


def clarification(missing, criteria):
    questions = {
        "DESCRIPTION": "Bạn muốn tìm ảnh có nội dung gì?",
        "NEW_NAME": "Bạn muốn đặt tên album là gì?",
        "PHOTOS": "Bạn muốn dùng những ảnh nào? Hãy chọn ảnh hoặc nói rõ số thứ tự.",
        "TIME": "Bạn muốn tìm ảnh trong khoảng thời gian nào?",
        "LOCATION": "Bạn muốn tìm ảnh ở tỉnh/thành nào?",
        "ALBUM": "Bạn muốn dùng album nào?",
    }
    question = " ".join(questions[key] for key in dict.fromkeys(missing) if key in questions)
    summary = criteria_summary(criteria)
    return (question or "Hãy kiểm tra lại điều kiện chưa hợp lệ.") + (f" Đang giữ: {summary}." if summary else "")


def suggestions(state, kind, search_status, *, can_undo=False, retryable=False):
    result = []
    criteria = state.criteria.model_dump() if state.criteria else CriteriaContext().model_dump()
    if retryable:
        return []  # Retry uses an explicit UI action, never a new ambiguous natural-language command.
    if kind == "SEARCH_RESULT" and search_status != "FAILED":
        if search_status != "EMPTY" and state.focusPhotoIds:
            result.append("Tạo album từ các ảnh vừa tìm")
        if criteria.get("dateFrom") or criteria.get("dateTo"):
            result.append("Bỏ điều kiện thời gian")
        if criteria.get("provinceCode"):
            result.append("Bỏ điều kiện địa điểm")
        if criteria.get("ocrKeyword"):
            result.append("Bỏ điều kiện chữ trong ảnh")
        result.append("Tìm ảnh khác")
    elif kind == "CLARIFICATION" and state.currentTask != "NONE":
        result.append("Hủy yêu cầu")
    elif kind == "ERROR":
        result.append("Hủy yêu cầu")
    if can_undo:
        result.append("Hoàn tác")
    return list(dict.fromkeys(result))[:4]
