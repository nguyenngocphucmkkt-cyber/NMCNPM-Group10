"""SQL của module thư viện trên bảng 003 (photos, upload_items, image_jobs) và quota ở users.

Mọi hàm nhận connection đang trong giao dịch do service mở; repository không tự commit.
Thứ tự khóa: users -> processing_requests -> upload_items/photos -> image_jobs, cùng chiều với
begin_request của Cương và luồng xóa ảnh (T2 §4.2.8).
"""

from __future__ import annotations

import re
from uuid import UUID, uuid4

JOB_TYPES = ("METADATA", "OCR", "EMBEDDING")
_NAME_SUFFIX = re.compile(r"^(?P<stem>.*?)(?: \((?P<n>\d+)\))?$")


def lock_owner(conn, owner_id: UUID) -> dict | None:
    return conn.execute(
        """SELECT u.user_id, u.used_bytes, p.limit_bytes FROM users u
           JOIN storage_plans p USING (plan_id) WHERE u.user_id = %s FOR UPDATE OF u""",
        (owner_id,),
    ).fetchone()


def quota(conn, owner_id: UUID) -> dict:
    row = conn.execute(
        """SELECT u.used_bytes, p.limit_bytes,
                  COALESCE((SELECT SUM(reserved_bytes) FROM upload_items i
                            WHERE i.owner_id = u.user_id AND i.reserved_bytes > 0), 0)::bigint AS reserved_bytes
           FROM users u JOIN storage_plans p USING (plan_id) WHERE u.user_id = %s""",
        (owner_id,),
    ).fetchone()
    used, reserved, limit = row["used_bytes"], row["reserved_bytes"], row["limit_bytes"]
    return {
        "usedBytes": used,
        "reservedBytes": reserved,
        "limitBytes": limit,
        "availableBytes": max(limit - used - reserved, 0),
    }


def item_ids_taken(conn, owner_id: UUID, item_ids: list[UUID]) -> bool:
    return (
        conn.execute(
            "SELECT 1 FROM upload_items WHERE owner_id = %s AND item_id = ANY(%s) LIMIT 1", (owner_id, item_ids)
        ).fetchone()
        is not None
    )


def insert_reserved_items(conn, owner_id: UUID, request_id: UUID, files: list[dict]) -> None:
    """Giữ chỗ từng mục. Key Storage chỉ được cấp khi một lượt PUT bắt đầu (attempt_keys)."""
    for file in files:
        conn.execute(
            """INSERT INTO upload_items (owner_id, item_id, request_id, expected_bytes, reserved_bytes,
                   photo_id_history, stored_name, status)
               VALUES (%s, %s, %s, %s, %s, %s, %s, 'RESERVED')""",
            (owner_id, file["item_id"], request_id, file["size_bytes"], file["size_bytes"], uuid4(), file["name"]),
        )


def attempt_keys(owner_id: UUID, photo_id: UUID, attempt_id: UUID, name: str) -> tuple[str, str]:
    """Key gốc và thumbnail riêng cho một lượt truyền; lượt khác không bao giờ trùng key."""
    extension = name.rsplit(".", 1)[-1].lower()
    prefix = f"{owner_id}/{photo_id}/{attempt_id}"
    return f"{prefix}/original.{extension}", f"{prefix}/thumb.jpg"


def request_items(conn, owner_id: UUID, request_id: UUID) -> list[dict]:
    """Các mục theo đúng thứ tự trong input của yêu cầu."""
    return conn.execute(
        """SELECT i.* FROM upload_items i
           JOIN processing_requests r ON (r.owner_id, r.request_id) = (i.owner_id, i.request_id)
           CROSS JOIN LATERAL jsonb_array_elements(r.input -> 'targets') WITH ORDINALITY AS t(target, position)
           WHERE i.owner_id = %s AND i.request_id = %s
             AND (t.target ->> 'target_id_history')::uuid = i.item_id
           ORDER BY t.position""",
        (owner_id, request_id),
    ).fetchall()


def get_item(conn, owner_id: UUID, request_id: UUID, item_id: UUID, *, lock: bool = False) -> dict | None:
    return conn.execute(
        "SELECT * FROM upload_items WHERE owner_id = %s AND request_id = %s AND item_id = %s"
        + (" FOR UPDATE" if lock else ""),
        (owner_id, request_id, item_id),
    ).fetchone()


def set_item(conn, owner_id: UUID, item_id: UUID, **fields) -> dict:
    assignments = ", ".join(f"{column} = %({column})s" for column in fields)
    return conn.execute(
        f"""UPDATE upload_items SET {assignments}, updated_at = clock_timestamp()
            WHERE owner_id = %(owner)s AND item_id = %(item)s RETURNING *""",
        {**fields, "owner": owner_id, "item": item_id},
    ).fetchone()


def unique_name(conn, owner_id: UUID, name: str) -> str:
    """bien.jpg -> bien (1).jpg -> bien (2).jpg. Gọi khi đã khóa users nên không chạy xen."""
    stem, dot, extension = name.rpartition(".")
    if not dot:
        stem, extension = name, ""
    suffix = f".{extension}" if dot else ""
    taken = {
        row["name"]
        for row in conn.execute(
            "SELECT name FROM photos WHERE owner_id = %s AND (name = %s OR name LIKE %s)",
            (owner_id, name, stem.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + " (%)" + suffix),
        ).fetchall()
    }
    if name not in taken:
        return name
    counter = 1
    while True:
        candidate = f"{stem} ({counter}){suffix}"
        if len(candidate) > 255:
            room = 255 - len(f" ({counter}){suffix}")
            candidate = f"{stem[:room]} ({counter}){suffix}"
        if (
            candidate not in taken
            and not conn.execute(
                "SELECT 1 FROM photos WHERE owner_id = %s AND name = %s", (owner_id, candidate)
            ).fetchone()
        ):
            return candidate
        counter += 1


def insert_photo_and_jobs(conn, *, owner_id, photo_id, name, item, checked, thumbnail_key) -> dict:
    photo = conn.execute(
        """INSERT INTO photos (photo_id, owner_id, name, storage_key, thumbnail_key, format, size_bytes,
               width, height, uploaded_at)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, clock_timestamp()) RETURNING *""",
        (
            photo_id,
            owner_id,
            name,
            item["storage_key"],
            thumbnail_key,
            checked.format,
            item["expected_bytes"],
            checked.width,
            checked.height,
        ),
    ).fetchone()
    for job_type in JOB_TYPES:
        conn.execute(
            """INSERT INTO image_jobs (job_id, photo_id, job_type, status, next_attempt_at)
               VALUES (%s, %s, %s, 'PENDING', clock_timestamp())""",
            (uuid4(), photo_id, job_type),
        )
    conn.execute("UPDATE users SET used_bytes = used_bytes + %s WHERE user_id = %s", (item["expected_bytes"], owner_id))
    return photo


def get_photo(conn, owner_id: UUID, photo_id: UUID, *, lock_share: bool = False) -> dict | None:
    return conn.execute(
        "SELECT * FROM photos WHERE owner_id = %s AND photo_id = %s AND lifecycle = 'ACTIVE'"
        + (" FOR SHARE" if lock_share else ""),
        (owner_id, photo_id),
    ).fetchone()


def list_photos(conn, owner_id: UUID, limit: int, after: tuple | None, collection="all") -> list[dict]:
    clauses = ["owner_id=%s", "lifecycle='ACTIVE'"]
    params = [owner_id]
    if collection == "favorites":
        clauses.append("is_favorite")
    elif collection == "memories":
        captured = "(captured_at AT TIME ZONE 'Asia/Ho_Chi_Minh')"
        today = "(CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Ho_Chi_Minh')"
        clauses += [f"TO_CHAR({captured}, 'MMDD') = TO_CHAR({today}, 'MMDD')",
                    f"EXTRACT(YEAR FROM {today}) - EXTRACT(YEAR FROM {captured}) IN (1,2,5,10)"]
    if after:
        clauses.append("(uploaded_at,photo_id)<(%s,%s)")
        params.extend(after)
    return conn.execute("SELECT * FROM photos WHERE " + " AND ".join(clauses)
                        + " ORDER BY uploaded_at DESC,photo_id DESC LIMIT %s", [*params, limit]).fetchall()


def active_ids(conn, owner_id: UUID, photo_ids: list[UUID], *, lock: bool) -> set[UUID]:
    rows = conn.execute(
        "SELECT photo_id FROM photos WHERE owner_id = %s AND photo_id = ANY(%s) AND lifecycle = 'ACTIVE'"
        + (" FOR SHARE" if lock else ""),
        (owner_id, list(photo_ids)),
    ).fetchall()
    return {row["photo_id"] for row in rows}


def has_content(conn, owner_id, digest):
    return conn.execute(
        """SELECT 1 FROM upload_items i JOIN photos p ON p.photo_id = i.photo_id
           WHERE i.owner_id = %s AND p.owner_id = %s AND p.lifecycle = 'ACTIVE'
             AND i.status = 'STORED' AND i.content_sha256 = %s LIMIT 1""",
        (owner_id, owner_id, digest),
    ).fetchone() is not None
