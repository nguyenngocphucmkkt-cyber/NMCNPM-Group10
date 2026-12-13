from datetime import datetime, time, timedelta, timezone
import unicodedata
import json
import os
from psycopg.types.json import Jsonb
from api.core.config import DEFAULT_SEARCH_MIN_COSINE
from .types import Criteria, Failure

VN = timezone(timedelta(hours=7))


def indexing_in_progress(db, owner):
    return db.execute(
        """SELECT EXISTS (SELECT 1 FROM library_search_photos
            WHERE owner_id=%s AND lifecycle='ACTIVE'
            AND (metadata_status IN ('PENDING','RUNNING') OR ocr_status IN ('PENDING','RUNNING')
                 OR embedding_status IN ('PENDING','RUNNING'))
            AND metadata_status <> 'FAILED' AND ocr_status <> 'FAILED' AND embedding_status <> 'FAILED')""",
        (owner,),
    ).fetchone()[0]


def rank(db, owner, criteria, embedding, model, revision):
    """Filter before assigning ranks. All user values are bound parameters."""
    stamp = "captured_at" if criteria.timeType == "CAPTURED" else "uploaded_at"
    conditions = [
        "owner_id=%s",
        "lifecycle='ACTIVE'",
        "metadata_status='SUCCEEDED'",
        "ocr_status='SUCCEEDED'",
        "embedding_status='SUCCEEDED'",
    ]
    args = [owner]
    if criteria.timeType == "CAPTURED":
        conditions.append("captured_at IS NOT NULL")
    if criteria.dateFrom:
        conditions.append(stamp + ">=%s")
        args.append(datetime.combine(criteria.dateFrom, time.min, VN))
    if criteria.dateTo:
        conditions.append(stamp + "<%s::timestamptz + interval '24 hours'")
        args.append(datetime.combine(criteria.dateTo, time.min, VN))
    if criteria.provinceCode:
        conditions.append("province_code=%s AND latitude IS NOT NULL AND longitude IS NOT NULL")
        args.append(criteria.provinceCode)
    eligible = " FROM library_search_photos WHERE " + " AND ".join(conditions)
    cap = min(100, int(os.getenv("SEARCH_MAX_RESULTS", 100)))
    if embedding is None and not criteria.ocrKeyword:
        return [
            row[0]
            for row in db.execute(
                "SELECT photo_id" + eligible + " ORDER BY " + stamp + " DESC, photo_id LIMIT %s",
                [*args, cap],
            )
        ]
    lists = []
    if embedding is not None:
        vec = json.dumps(embedding, allow_nan=False)
        rows = db.execute(
            "SELECT photo_id, 1-(embedding <=> %s::vector) AS sim"
            + eligible
            + " AND model_name=%s AND model_version=%s AND vector_norm(embedding)>0"
            " AND 1-(embedding <=> %s::vector) >= %s ORDER BY sim DESC, photo_id",
            [vec, *args, model, revision, vec, float(os.getenv("SEARCH_MIN_COSINE", DEFAULT_SEARCH_MIN_COSINE))],
        )
        lists.append([row[0] for row in rows])
    if criteria.ocrKeyword:
        term = unicodedata.normalize("NFKD", criteria.ocrKeyword.casefold().replace("đ", "d"))
        term = " ".join("".join(c for c in term if not unicodedata.combining(c)).split())
        if not term:
            return fuse_rankings(lists, cap)
        rows = db.execute(
            "SELECT photo_id" + eligible + " AND strpos(ocr_normalized, %s)>0 ORDER BY"
            " (length(ocr_normalized)-length(replace(ocr_normalized,%s,''))) DESC, photo_id",
            [*args, term, term],
        )
        lists.append([row[0] for row in rows])
    return fuse_rankings(lists, cap)


def fuse_rankings(lists, cap):
    scores = {}
    matches = {}
    k = int(os.getenv("SEARCH_RRF_K", 60))
    for ids in lists:
        for position, photo_id in enumerate(ids, 1):
            matches[photo_id] = matches.get(photo_id, 0) + 1
            scores[photo_id] = scores.get(photo_id, 0) + 1 / (k + position)
    return sorted(scores, key=lambda p: (-matches[p], -scores[p], p))[:cap]


def save(db, owner, search_id, criteria, status, missing, ids):
    db.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s,5))", (str(owner),))
    filters = dict(
        time_type=criteria.timeType,
        date_from=criteria.dateFrom,
        date_to=criteria.dateTo,
        province_code=criteria.provinceCode,
    )
    db.execute(
        "INSERT INTO search_records(search_id,owner_id,query_text,ocr_keyword,filters,status,missing)"
        " VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (
            search_id,
            owner,
            criteria.contentText,
            criteria.ocrKeyword,
            Jsonb(json.loads(json.dumps(filters, default=str))),
            status,
            missing,
        ),
    )
    with db.cursor() as cur:
        cur.executemany(
            "INSERT INTO search_results VALUES (%s,%s,%s,%s)",
            [(search_id, n, p, p) for n, p in enumerate(ids, 1)],
        )
    db.execute(
        "DELETE FROM search_records WHERE search_id IN (SELECT search_id FROM search_records"
        " WHERE owner_id=%s ORDER BY created_at DESC, search_id OFFSET %s)",
        (owner, min(10, int(os.getenv("SEARCH_HISTORY_LIMIT", 10)))),
    )


def page(db, owner, search_id, offset=0):
    head = db.execute(
        "SELECT status,missing FROM search_records WHERE owner_id=%s AND search_id=%s", (owner, search_id)
    ).fetchone()
    if not head:
        raise Failure("NOT_FOUND", "Không tìm thấy lượt tìm kiếm.", 404)
    rows = db.execute(
        "SELECT r.photo_id_history, r.position, p.photo_id IS NOT NULL FROM search_results r"
        " LEFT JOIN library_search_photos p ON p.photo_id=r.photo_id AND p.owner_id=%s AND p.lifecycle='ACTIVE'"
        " WHERE r.search_id=%s ORDER BY r.position",
        (owner, search_id),
    ).fetchall()
    return partition(search_id, head[0], head[1], rows, offset)


def current_availability(db, owner, snapshot):
    items = snapshot["items"]
    ids = [item["photoId"] for item in items]
    available = {
        str(row[0])
        for row in db.execute(
            "SELECT photo_id FROM library_search_photos WHERE owner_id=%s AND lifecycle='ACTIVE'"
            " AND photo_id = ANY(%s::uuid[])",
            (owner, ids),
        )
    }
    return {**snapshot, "items": [{**item, "available": item["photoId"] in available} for item in items]}


def partition(search_id, status, missing, rows, offset):
    end = offset + min(30, int(os.getenv("SEARCH_PAGE_SIZE", 30)))
    return dict(
        searchId=str(search_id) if search_id else None,
        status=status,
        missing=missing,
        total=len(rows),
        nextOffset=end if end < len(rows) else None,
        items=[
            dict(photoId=str(p), position=n, available=available) for p, n, available in rows[offset:end]
        ],
    )


def history(db, owner):
    rows = db.execute(
        "SELECT search_id,created_at,query_text,ocr_keyword,filters,status FROM search_records"
        " WHERE owner_id=%s ORDER BY created_at DESC,search_id",
        (owner,),
    )
    return [
        dict(
            searchId=s,
            createdAt=t,
            status=status,
            criteria=Criteria(
                contentText=q,
                ocrKeyword=k,
                timeType=f["time_type"],
                dateFrom=f["date_from"],
                dateTo=f["date_to"],
                provinceCode=f["province_code"],
            ),
        )
        for s, t, q, k, f, status in rows
    ]
