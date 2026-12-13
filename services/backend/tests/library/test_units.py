"""Kiểm tra thuần (không DB): đầu vào giữ chỗ, cursor, DTO và kiểm ảnh."""

import io
from datetime import UTC, datetime, timedelta, timezone
from uuid import uuid4

import pytest
from api.library.errors import LibraryError
from api.library.images import check_image, make_thumbnail
from api.library.service import _decode_cursor, _encode_cursor, item_view, photo_view, validate_items
from services.backend.tests.library.helpers import jpeg
from PIL import Image


@pytest.mark.parametrize("database_status,public_status", [
    ("RESERVED", "PENDING"), ("UPLOADING", "UPLOADING"), ("STORED", "STORED"),
    ("CLEANUP_PENDING", "FAILED"), ("FAILED", "FAILED"),
])
def test_upload_dto_maps_database_status_to_contract(database_status, public_status):
    row = {"item_id": uuid4(), "stored_name": "a.jpg", "expected_bytes": 10,
           "status": database_status, "photo_id_history": uuid4(),
           "last_error": "STORAGE_UNAVAILABLE: Storage offline"}
    view = item_view(row)
    assert view["status"] == public_status
    assert (view["photoId"] is not None) == (database_status == "STORED")
    if database_status == "CLEANUP_PENDING":
        assert view["error"]["retryable"] is True


def test_validate_items_trims_and_rejects_duplicates():
    item = str(uuid4())
    files = validate_items([{"itemId": item, "name": "  bien.JPG ", "sizeBytes": 5}], 10)
    assert files == [{"item_id": item, "name": "bien.JPG", "size_bytes": 5}]
    with pytest.raises(LibraryError):
        validate_items([{"itemId": item, "name": "a.jpg", "sizeBytes": 1}] * 2, 10)
    with pytest.raises(LibraryError) as error:
        validate_items([{"itemId": item, "name": "a.jpg", "sizeBytes": 11}], 10)
    assert error.value.status_code == 413


def test_cursor_round_trip_and_owner_binding():
    owner = uuid4()
    row = {"uploaded_at": datetime(2026, 12, 4, 1, 0, tzinfo=timezone(timedelta(hours=7))), "photo_id": uuid4()}
    cursor = _encode_cursor(owner, row)
    assert _decode_cursor(cursor, owner) == (row["uploaded_at"], row["photo_id"])
    with pytest.raises(LibraryError):
        _decode_cursor(cursor, uuid4())


def test_photo_view_hides_keys_and_coordinates():
    row = {
        "photo_id": uuid4(),
        "name": "a.jpg",
        "size_bytes": 1,
        "lifecycle": "ACTIVE",
        "metadata_status": "SUCCEEDED",
        "ocr_status": "PENDING",
        "embedding_status": "PENDING",
        "uploaded_at": datetime(2026, 12, 3, 18, 0, tzinfo=UTC),
        "captured_at": None,
        "province_code": None,
        "thumbnail_key": "k",
        "storage_key": "secret/key",
        "is_favorite": True,
        "latitude": 21.0,
    }
    view = photo_view(row)
    assert view["isFavorite"] is True
    assert view["uploadedAt"] == "2026-12-04T01:00:00+07:00"
    assert "storage_key" not in str(view) and "latitude" not in view and view["thumbnailAvailable"] is True


def test_check_image_and_thumbnail_orientation():
    exif = Image.Exif()
    exif[0x0112] = 6
    buffer = io.BytesIO()
    Image.new("RGB", (1000, 500), "white").save(buffer, "JPEG", exif=exif)
    checked = check_image(buffer, declared_name="a.jpeg", max_pixels=10**7)
    assert (checked.format, checked.width, checked.height) == ("jpeg", 1000, 500)
    thumb = Image.open(io.BytesIO(make_thumbnail(buffer)))
    assert thumb.size == (256, 512)  # Đã xoay theo EXIF và thu về cạnh dài 512.
    with pytest.raises(LibraryError):
        check_image(io.BytesIO(jpeg()), declared_name="a.jpg", max_pixels=100)


def test_check_image_accepts_phone_jpeg_with_embedded_second_image():
    # Ảnh .jpg của nhiều điện thoại có ảnh phụ bên trong; Pillow gọi định dạng này là MPO.
    main, extra = Image.new("RGB", (64, 32), "white"), Image.new("RGB", (16, 8), "black")
    buffer = io.BytesIO()
    main.save(buffer, "MPO", save_all=True, append_images=[extra])
    assert Image.open(buffer).format == "MPO"
    checked = check_image(buffer, declared_name="PXL_20261210.jpg", max_pixels=10**7)
    assert (checked.format, checked.content_type) == ("jpg", "image/jpeg")
    assert (checked.width, checked.height) == (64, 32)
    assert Image.open(io.BytesIO(make_thumbnail(buffer))).size == (64, 32)
