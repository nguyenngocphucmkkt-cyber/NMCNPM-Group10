"""Lỗi phân loại đã gặp khi chạy trợ lý với OpenAI thật trên máy demo (10/12/2026).

Mỗi test giả lập đúng kết quả lệch của LLM; máy chủ phải tự sửa dựa trên câu người dùng.
"""
from uuid import uuid4

from api.assistant.service import normalize_intent
from api.integrations.llm.models import IntentState
from services.backend.tests.assistant.helpers import OWNER_A, PHOTO_A, PHOTO_A2, intent

ALBUM_BIEN = {"kind": "ALBUM_NAME", "position": None, "name": "Biển"}


def send(rig, value, text):
    rig.parser.values.append(value)
    return rig.service.handle_message(OWNER_A, rig.conversation, text, uuid4())


def search_beach(rig):
    reply = send(rig, intent(changes={"contentText": "biển"}), "Tìm ảnh biển")
    assert reply["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]


def test_create_album_named_like_existing_album_becomes_new_album_proposal(rig):
    # LLM trả tên album mới dưới dạng tham chiếu album có sẵn và để trống albumName.
    search_beach(rig)
    reply = send(rig, intent(task="CREATE_ALBUM", references=[ALBUM_BIEN]), "tạo album Biển từ ảnh này")
    assert reply["reply"]["kind"] == "PROPOSAL", reply["reply"]
    assert reply["proposal"]["albumName"] == "Biển"
    assert reply["proposal"]["photoIds"] == [str(PHOTO_A), str(PHOTO_A2)]
    assert not rig.uow.state.albums


def test_create_album_misread_as_add_photos_is_corrected(rig):
    search_beach(rig)
    reply = send(rig, intent(task="ADD_PHOTOS", references=[ALBUM_BIEN]), "tạo album Biển từ các ảnh vừa tìm")
    assert reply["state"]["currentTask"] == "CREATE_ALBUM"
    assert reply["reply"]["kind"] == "PROPOSAL", reply["reply"]
    assert reply["proposal"]["albumName"] == "Biển"


def test_user_can_recover_after_wrong_album_task(rig):
    search_beach(rig)
    reply = send(rig, intent(task="ADD_PHOTOS", references=[ALBUM_BIEN]), "thêm ảnh này vào album Biển")
    assert reply["reply"]["kind"] == "ERROR"
    assert "ACTION_NOT_SUPPORTED" in reply["reply"]["content"]
    assert reply["state"]["currentTask"] == "SEARCH"
    reply = send(rig, intent(task=None), "tạo album mới mà")
    assert reply["state"]["currentTask"] == "CREATE_ALBUM"
    assert "ALBUM" not in reply["state"]["missingInfo"]
    assert reply["state"]["missingInfo"] == ["NEW_NAME"]


def test_followup_keeps_condition_when_llm_clears_it_without_being_asked(rig):
    send(rig, intent(changes={"contentText": "đồ ăn"}), "tìm giúp tôi ảnh có đồ ăn")
    reply = send(rig, intent(task=None, changes={"contentText": None, "ocrKeyword": "PHỞ"}), "chỉ lấy ảnh có chữ PHỞ")
    assert reply["state"]["criteria"]["contentText"] == "đồ ăn"
    assert rig.search.calls[-1][1]["contentText"] == "đồ ăn"
    assert rig.search.calls[-1][1]["ocrKeyword"] == "PHỞ"


def test_followup_without_new_value_does_not_ask_for_description_again(rig):
    send(rig, intent(changes={"contentText": "đồ ăn"}), "tìm giúp tôi ảnh có đồ ăn")
    reply = send(rig, intent(task=None, changes={"contentText": None}, missing=["DESCRIPTION"]), "chỉ lấy ảnh có chữ")
    assert reply["state"]["criteria"]["contentText"] == "đồ ăn"
    assert reply["state"]["missingInfo"] == [] and reply["reply"]["kind"] == "SEARCH_RESULT"


def test_user_can_still_drop_a_condition_explicitly(rig):
    send(rig, intent(changes={"contentText": "đồ ăn", "ocrKeyword": "PHỞ"}), "tìm ảnh đồ ăn có chữ PHỞ")
    reply = send(rig, intent(task=None, changes={"ocrKeyword": None}), "bỏ điều kiện chữ đi")
    assert reply["state"]["criteria"]["ocrKeyword"] is None
    assert reply["state"]["criteria"]["contentText"] == "đồ ăn"


def test_search_never_asks_for_album_or_album_name(rig):
    reply = send(rig, intent(missing=["ALBUM", "NEW_NAME", "DESCRIPTION"]), "tìm ảnh hôm đó")
    assert reply["state"]["missingInfo"] == ["DESCRIPTION"]


def test_create_album_card_does_not_ask_for_existing_album(rig):
    for text in ("tạo album", "tạo album đi", "tạo album đó"):
        reply = send(rig, intent(task="CREATE_ALBUM", missing=["ALBUM", "NEW_NAME", "DESCRIPTION"]), text)
    assert reply["conditionCard"] is not None
    assert "ALBUM" not in reply["conditionCard"]["missingInfo"]
    assert "NEW_NAME" in reply["conditionCard"]["missingInfo"]


def test_add_photos_to_existing_album_is_left_alone():
    state = IntentState()
    value = intent(task="ADD_PHOTOS", references=[ALBUM_BIEN])
    assert normalize_intent(value, "thêm ảnh này vào album Biển", state) == value


def test_out_of_scope_is_left_alone():
    value = intent(task=None, out=True)
    assert normalize_intent(value, "tạo album thời tiết hôm nay?", IntentState()) == value


def test_empty_parse_retains_literal_subject_and_quoted_text(rig):
    reply = send(rig, intent(missing=["DESCRIPTION"]), "Tìm mấy tấm chụp ngoài biển")
    assert "biển" in reply["state"]["criteria"]["contentText"]
    reply = send(rig, intent(), "Tìm ảnh có chữ “Đà Lạt”")
    assert reply["state"]["criteria"]["ocrKeyword"] == "Đà Lạt"
