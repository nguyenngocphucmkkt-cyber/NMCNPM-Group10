"""Vietnamese matching for control phrases and retrieval, not a replacement for intent parsing."""
import re
import unicodedata


def fold(text):
    text = unicodedata.normalize("NFKD", text.casefold()).replace("đ", "d")
    return " ".join("".join(char for char in text if not unicodedata.combining(char)).split())


def control_action(text):
    value = fold(text).strip(" .!?…")
    if value in {"huy", "huy yeu cau", "huy de xuat", "dung lai", "thoi khong lam nua", "cancel"}:
        return "CANCEL"
    if value in {"hoan tac", "quay lai dieu kien truoc", "undo", "bo thay doi vua roi"}:
        return "UNDO"
    return None


STOP_WORDS = set("anh hinh tim toi minh lay cac nhung ket qua cu luc truoc do ban dau dau tien quay lai tao album tu cho giup va cua nay lan o tai".split())


def search_terms(text):
    return [word for word in dict.fromkeys(re.findall(r"[a-z0-9]+", fold(text)))
            if word not in STOP_WORDS and len(word) > 1][:8]


def wants_history(text):
    return bool(re.search(r"\b(ban dau|dau tien|ket qua cu|luc truoc|truoc do|quay lai|lan truoc)\b", fold(text)))


def starts_new_search(text):
    # Explicit new-topic language must not silently retain filters from an earlier task.
    return bool(re.search(r"\b(tim moi|tim kiem moi|tim lai tu dau|chu de khac|tim anh khac|bat dau lai)\b", fold(text)))


def can_clear(field, text):
    value = fold(text)
    if not re.search(r"\b(bo|xoa|khong can|khong loc|bat ky|tat ca)\b", value):
        return False
    if re.search(r"\b(bo|xoa) (?:het |toan bo |tat ca )(?:cac )?dieu kien\b", value):
        return True
    words = {
        "contentText": r"noi dung|mo ta|chu de",
        "ocrKeyword": r"chu|ocr|van ban",
        "provinceCode": r"dia diem|tinh|thanh pho|noi chup|vi tri",
        "dateFrom": r"thoi gian|ngay|thang|nam|tu ngay",
        "dateTo": r"thoi gian|ngay|thang|nam|den ngay",
    }
    for clause in re.split(r"[,;.!]|\b(?:nhung|giu|van)\b", value):
        if re.search(r"\bkhong (?:duoc )?(?:bo|xoa)\b", clause):
            continue
        if re.search(r"\b(bo|xoa|khong can|khong loc|bat ky|tat ca)\b", clause) and re.search(
                r"\b(?:" + words.get(field, r"(?!)") + r")\b", clause):
            return True
    return False
