"""Dọn Storage bền vững cho từng lượt truyền (bảng upload_cleanup_tasks, migration 003).

Mỗi lượt PUT được "gài" một việc dọn (ARMED) ngay khi bắt đầu, trong cùng giao dịch cấp attempt_id:
- Lượt commit thành công: việc chuyển DONE trong cùng giao dịch commit, key thuộc ảnh.
- Lượt lỗi sau khi đã ghi Storage: mục sang CLEANUP_PENDING, việc sang PENDING đến hạn ngay.
- Tiến trình chết giữa chừng: việc ARMED đến hạn khi lượt bị coi là chết; reaper "rào" mục
  (UPLOADING -> CLEANUP_PENDING) trong DB trước khi xóa, nên lượt cũ không commit được nữa.
- Lượt bị tiếp quản: key của lượt cũ nằm trong namespace riêng, xóa không ảnh hưởng lượt mới.

Reaper chạy được ở nhiều nơi cùng lúc (luồng nền của API, lời gọi inline khi người dùng gửi lại,
tác vụ vận hành) vì mỗi việc được nhận bằng FOR UPDATE SKIP LOCKED + lease. Không xóa key đang được
bảng photos tham chiếu. Giữ chỗ chỉ được trả bằng một UPDATE có điều kiện (CLEANUP_PENDING và đúng
attempt_id), nên chạy lại hay hai reaper song song cũng chỉ trả đúng một lần.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

log = logging.getLogger("library.cleanup")

DEFAULT_BACKOFF_SECONDS = (30, 60, 120, 300, 600)  # Sau đó giữ 600 giây, thử tới khi Storage hồi phục.


class CleanupReaper:
    def __init__(
        self,
        uow,
        storage,
        *,
        stale_seconds: int,
        lease_seconds: int = 120,
        backoff_seconds: tuple[int, ...] = DEFAULT_BACKOFF_SECONDS,
        on_release: Callable | None = None,
    ):
        self.uow = uow
        self.storage = storage
        self.stale_seconds = stale_seconds
        self.lease_seconds = lease_seconds
        self.backoff_seconds = backoff_seconds
        # on_release(conn, owner_id, request_id): đồng bộ tiến độ yêu cầu khi mục được trả giữ chỗ.
        self.on_release = on_release

    # ------------------------------------------------------------------ dùng trong giao dịch của service
    def arm(self, conn, owner_id: UUID, item_id: UUID, attempt_id: UUID, keys: list[str]) -> None:
        """Gài việc dọn cho lượt mới; đến hạn khi lượt bị coi là chết (stale + lease để chắc chắn)."""
        conn.execute(
            """INSERT INTO upload_cleanup_tasks (attempt_id, owner_id, item_id, object_keys, status, next_attempt_at)
               VALUES (%s, %s, %s, %s, 'ARMED', clock_timestamp() + make_interval(secs => %s))""",
            (attempt_id, owner_id, item_id, keys, self.stale_seconds + self.lease_seconds),
        )

    @staticmethod
    def mark_done(conn, attempt_id: UUID) -> None:
        conn.execute(
            """UPDATE upload_cleanup_tasks SET status = 'DONE', next_attempt_at = NULL, lease_token = NULL,
                      lease_until = NULL, updated_at = clock_timestamp()
               WHERE attempt_id = %s AND status <> 'DONE'""",
            (attempt_id,),
        )

    @staticmethod
    def make_due(conn, attempt_id: UUID) -> None:
        """Lượt đã thua/lỗi: dọn ngay. Không đụng việc đang RUNNING (lease của reaper khác)."""
        conn.execute(
            """UPDATE upload_cleanup_tasks SET status = 'PENDING', next_attempt_at = clock_timestamp(),
                      updated_at = clock_timestamp()
               WHERE attempt_id = %s AND status IN ('ARMED', 'PENDING')""",
            (attempt_id,),
        )

    # ------------------------------------------------------------------ chạy việc dọn
    def run_once(self, limit: int = 20) -> int:
        """Xử lý tối đa `limit` việc đến hạn (hoặc RUNNING hết lease). Trả số việc đã nhận."""
        with self.uow.transaction(read_only=True) as conn:
            due = conn.execute(
                """SELECT attempt_id FROM upload_cleanup_tasks
                   WHERE (status IN ('ARMED', 'PENDING') AND next_attempt_at <= clock_timestamp())
                      OR (status = 'RUNNING' AND lease_until <= clock_timestamp())
                   ORDER BY next_attempt_at NULLS FIRST LIMIT %s""",
                (limit,),
            ).fetchall()
        handled = 0
        for row in due:
            if self.process(row["attempt_id"]):
                handled += 1
        return handled

    def process_item(self, owner_id: UUID, item_id: UUID) -> None:
        """Dọn ngay mọi việc còn mở của một mục (gọi khi người dùng gửi lại mục CLEANUP_PENDING)."""
        with self.uow.transaction(read_only=True) as conn:
            rows = conn.execute(
                """SELECT attempt_id FROM upload_cleanup_tasks
                   WHERE owner_id = %s AND item_id = %s AND status IN ('PENDING', 'RUNNING')""",
                (owner_id, item_id),
            ).fetchall()
        for row in rows:
            self.process(row["attempt_id"], force=True)

    def process(self, attempt_id: UUID, *, force: bool = False) -> bool:
        claimed = self._claim(attempt_id, force=force)
        if claimed is None:
            return False
        task, lease = claimed
        results = {}
        for key in task["object_keys"]:
            if self._referenced(key):
                results[key] = True  # Key thuộc ảnh đã lưu: không xóa, coi như xong.
                continue
            try:
                results[key] = bool(self.storage.delete(key))
            except Exception:  # noqa: BLE001 - lỗi Storage được ghi lại và thử lại theo lịch.
                results[key] = False
        self._finish(task, lease, results)
        return True

    def _claim(self, attempt_id: UUID, *, force: bool):
        with self.uow.transaction() as conn:
            head = conn.execute(
                "SELECT owner_id, item_id FROM upload_cleanup_tasks WHERE attempt_id = %s", (attempt_id,)
            ).fetchone()
            if head is None:
                return None
            # Cùng thứ tự khóa với upload: users -> upload_items -> upload_cleanup_tasks.
            conn.execute("SELECT 1 FROM users WHERE user_id = %s FOR UPDATE", (head["owner_id"],))
            item = conn.execute(
                "SELECT * FROM upload_items WHERE owner_id = %s AND item_id = %s FOR UPDATE",
                (head["owner_id"], head["item_id"]),
            ).fetchone()
            task = conn.execute(
                f"""SELECT *, clock_timestamp() AS now FROM upload_cleanup_tasks
                    WHERE attempt_id = %s AND (
                      (status IN ('ARMED', 'PENDING') AND ({"TRUE" if force else "next_attempt_at <= clock_timestamp()"}))
                      OR (status = 'RUNNING' AND lease_until <= clock_timestamp()))
                    FOR UPDATE SKIP LOCKED""",
                (attempt_id,),
            ).fetchone()
            if task is None:
                return None
            current = item is not None and item["attempt_id"] == attempt_id
            if current and item["status"] == "STORED":
                self.mark_done(conn, attempt_id)  # Lượt đã commit; key thuộc ảnh.
                return None
            if current and item["status"] == "UPLOADING":
                alive = conn.execute(
                    "SELECT %s > clock_timestamp() - make_interval(secs => %s) AS alive",
                    (item["updated_at"], self.stale_seconds),
                ).fetchone()["alive"]
                if alive:
                    conn.execute(
                        """UPDATE upload_cleanup_tasks SET status = 'ARMED',
                                  next_attempt_at = %s + make_interval(secs => %s), lease_token = NULL,
                                  lease_until = NULL, updated_at = clock_timestamp()
                           WHERE attempt_id = %s""",
                        (item["updated_at"], self.stale_seconds + self.lease_seconds, attempt_id),
                    )
                    return None
                # Lượt đã chết: rào trong DB trước khi xóa để lượt cũ không thể commit sau đó.
                conn.execute(
                    """UPDATE upload_items SET status = 'CLEANUP_PENDING',
                              last_error = 'STORAGE_UNAVAILABLE: Lượt truyền bị gián đoạn; đang dọn tệp.',
                              updated_at = clock_timestamp()
                       WHERE owner_id = %s AND item_id = %s""",
                    (head["owner_id"], head["item_id"]),
                )
            lease = uuid4()
            conn.execute(
                """UPDATE upload_cleanup_tasks SET status = 'RUNNING', next_attempt_at = NULL, lease_token = %s,
                          lease_until = clock_timestamp() + make_interval(secs => %s), updated_at = clock_timestamp()
                   WHERE attempt_id = %s""",
                (lease, self.lease_seconds, attempt_id),
            )
            return task, lease

    def _referenced(self, key: str) -> bool:
        with self.uow.transaction(read_only=True) as conn:
            return (
                conn.execute(
                    "SELECT 1 FROM photos WHERE storage_key = %s OR thumbnail_key = %s LIMIT 1", (key, key)
                ).fetchone()
                is not None
            )

    def _finish(self, task: dict, lease: UUID, results: dict[str, bool]) -> None:
        done = all(results.values())
        with self.uow.transaction() as conn:
            conn.execute("SELECT 1 FROM users WHERE user_id = %s FOR UPDATE", (task["owner_id"],))
            item = conn.execute(
                "SELECT * FROM upload_items WHERE owner_id = %s AND item_id = %s FOR UPDATE",
                (task["owner_id"], task["item_id"]),
            ).fetchone()
            owned = conn.execute(
                "SELECT 1 FROM upload_cleanup_tasks WHERE attempt_id = %s AND lease_token = %s FOR UPDATE",
                (task["attempt_id"], lease),
            ).fetchone()
            if owned is None:
                return  # Lease đã bị reaper khác lấy lại; kết quả lần này bỏ qua.
            if done:
                self.mark_done(conn, task["attempt_id"])
            else:
                delay = self.backoff_seconds[min(task["attempt_count"], len(self.backoff_seconds) - 1)]
                failed = [key.rsplit("/", 1)[-1] for key, ok in results.items() if not ok]
                conn.execute(
                    """UPDATE upload_cleanup_tasks SET status = 'PENDING', attempt_count = attempt_count + 1,
                              next_attempt_at = clock_timestamp() + make_interval(secs => %s), lease_token = NULL,
                              lease_until = NULL, last_error = %s, updated_at = clock_timestamp()
                       WHERE attempt_id = %s""",
                    (delay, f"Chưa xóa được: {', '.join(failed)}", task["attempt_id"]),
                )
            if item is None or item["attempt_id"] != task["attempt_id"] or item["status"] != "CLEANUP_PENDING":
                return  # Lượt cũ đã bị thay hoặc mục không còn chờ dọn: không đụng quota.
            original_ok = results.get(item["storage_key"], True)
            thumbnail_key = task["object_keys"][1] if len(task["object_keys"]) > 1 else None
            cleanup = {"original_deleted": original_ok, "thumbnail_deleted": results.get(thumbnail_key, True)}
            if done:
                # Trả giữ chỗ đúng một lần: chỉ mục CLEANUP_PENDING của đúng attempt này mới chuyển FAILED.
                conn.execute(
                    """UPDATE upload_items SET status = 'FAILED', reserved_bytes = 0, cleanup = %s,
                              updated_at = clock_timestamp()
                       WHERE owner_id = %s AND item_id = %s AND status = 'CLEANUP_PENDING' AND attempt_id = %s""",
                    (Jsonb(cleanup), task["owner_id"], task["item_id"], task["attempt_id"]),
                )
                if self.on_release is not None:
                    self.on_release(conn, task["owner_id"], item["request_id"])
            else:
                conn.execute(
                    "UPDATE upload_items SET cleanup = %s, updated_at = clock_timestamp() "
                    "WHERE owner_id = %s AND item_id = %s",
                    (Jsonb(cleanup), task["owner_id"], task["item_id"]),
                )


class CleanupScheduler:
    """Luồng nền gọi reaper.run_once theo chu kỳ; dừng gọn khi app tắt. Việc nằm trong DB nên
    khởi động lại tiến trình sẽ tiếp tục các việc còn dở."""

    def __init__(self, reaper: CleanupReaper, interval_seconds: float, resume_deletions=None):
        self.reaper = reaper
        self.resume_deletions = resume_deletions
        self.interval = interval_seconds
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="library-cleanup", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 10) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout)

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.reaper.run_once()
                if self.resume_deletions:
                    self.resume_deletions()
            except Exception as exc:  # noqa: BLE001 - mất DB tạm thời: thử lại ở chu kỳ sau.
                log.warning("Dọn Storage lỗi tạm thời: %s", type(exc).__name__)
            self._stop.wait(self.interval)
