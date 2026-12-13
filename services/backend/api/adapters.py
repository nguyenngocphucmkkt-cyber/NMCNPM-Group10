"""Nối port của các module. Không chứa quy tắc nghiệp vụ riêng.

| Port cần | Bên cung cấp |
|---|---|
| SearchService.requests.run (Huy) | processing_requests của nền Backend |
| SearchService.translate (Huy) | LlmGateway.translateDescription (Quân) |
| SearchPort, RateLimiter (Quân) | SearchService.for_agent, AccountBudget (Huy) |
| CriteriaValidator, TokenCounter (Quân) | danh mục tỉnh 003, ước lượng token |
"""

import json
import math
import unicodedata
from contextlib import contextmanager
from uuid import UUID

from psycopg.rows import tuple_row
from psycopg.types.json import Jsonb
from pydantic import ValidationError

from api.assistant.domain import AssistantError
from api.assistant.ports import SearchResult
from api.core.config import REPO_ROOT
from api.core.errors import ApiError
from api.core.requests import begin_request, get_request, update_request
from api.integrations.llm.gateway import LlmError
from api.integrations.llm.models import ParsedIntent
from api.library.errors import storage_unavailable
from api.library.storage import StorageError
from api.search.types import Criteria, Failure

PROVINCE_CATALOG = REPO_ROOT / "db/seed/phuc_provinces/provinces.catalog.json"


class PoolHandle:
    """Pool chỉ có sau khi app khởi động; service giữ handle này thay vì pool."""

    def __init__(self):
        self.pool = None

    def connection(self):
        if self.pool is None:
            raise RuntimeError("API chưa khởi động pool kết nối.")
        return self.pool.connection()


@contextmanager
def tuple_rows(connection):
    """Module tìm kiếm đọc hàng theo vị trí, còn pool chung trả dict."""
    previous = connection.row_factory
    connection.row_factory = tuple_row
    try:
        yield connection
    finally:
        connection.row_factory = previous


def search_connect(pool):
    @contextmanager
    def connect():
        with pool.connection() as connection, connection.transaction(), tuple_rows(connection):
            yield connection

    return connect


def rate_limited(seconds=1):
    return Failure(
        "RATE_LIMITED", "Vui lòng đợi trước khi gửi yêu cầu mới.", 429, True, retry_after=seconds
    )


class SearchRequests:
    """Guard idempotency của POST /searches: kết quả/lỗi và lịch sử ghi trong cùng giao dịch."""

    def __init__(self, uow, budget):
        self.uow, self.budget = uow, budget

    def run(self, owner, request_id, payload, execute, restore):
        # Giao dịch của lượt đang chạy giữ khóa tài khoản; từ chối sớm thay vì xếp hàng sau khóa.
        if self.budget.busy(owner) and not self._known(owner, request_id):
            raise rate_limited()
        with self.uow.transaction() as connection:
            row, created = begin_request(connection, owner, request_id, "SEARCH", payload)
            if created:
                response = self._execute(connection, owner, request_id, execute)
            else:
                response = row["result"].get("http_response")
                if response and "ranked" in response["body"]:
                    with tuple_rows(connection):
                        restored = restore(connection, response["body"])
                    response = {"status": 200, "body": restored}
                    if "ranked" not in restored:
                        connection.execute(
                            "UPDATE processing_requests SET result=jsonb_set(result,'{http_response}',%s)"
                            " WHERE owner_id=%s AND request_id=%s", (Jsonb(response), owner, request_id),
                        )
        if response is None:
            raise ApiError(409, "REQUEST_IN_PROGRESS", "Yêu cầu đã được nhận.", True)
        body = response["body"]
        if response["status"] != 200:
            raise Failure(body["code"], body["message"], response["status"], body["retryable"])
        return body

    @staticmethod
    def pending_page(db, owner, search_id):
        row = db.execute(
            "SELECT result->'http_response'->'body' FROM processing_requests"
            " WHERE owner_id=%s AND request_type='SEARCH' AND result_ref=%s"
            " AND (result->'http_response'->'body') ? 'ranked'", (owner, search_id),
        ).fetchone()
        return row[0] if row else None

    def _known(self, owner, request_id):
        with self.uow.transaction(read_only=True) as connection:
            try:
                get_request(connection, owner, request_id)
            except ApiError:
                return False
            return True

    def _execute(self, connection, owner, request_id, execute):
        try:
            with self.uow.savepoint(connection), tuple_rows(connection):
                body = execute(connection)
        except Failure as failure:
            if failure.status == 429:
                raise  # Chưa nhận lượt: rollback cả phần giữ requestId.
            error = {
                "code": failure.code,
                "message": str(failure),
                "retryable": failure.retryable,
            }
            response = {"status": failure.status, "body": error}
            update_request(
                connection,
                owner,
                request_id,
                status="FAILED",
                result_patch={"error": error, "http_response": response},
            )
            return response
        response = {"status": 200, "body": json.loads(json.dumps(body, default=str))}
        update_request(
            connection,
            owner,
            request_id,
            status="SUCCEEDED",
            result_type="search",
            result_ref=UUID(body["searchId"]),
            result_patch={"http_response": response},
        )
        return response


class SharedTurnLimiter:
    """RateLimiter của hội thoại trên cùng AccountBudget với tìm trực tiếp."""

    def __init__(self, budget):
        self.budget = budget

    def ensure_idle(self, owner_id):
        if self.budget.busy(owner_id):
            raise rate_limited()

    def acquire(self, owner_id):
        turn = self.budget.turn(owner_id)
        turn.__enter__()
        return turn

    def release(self, permit):
        permit.__exit__(None, None, None)


class AgentSearch:
    """SearchPort: lượt chat đã giữ permit nên không tính lượt hay ghi lịch sử trực tiếp lần nữa."""

    def __init__(self, service):
        self.service = service

    def search(self, owner_id, criteria, *, origin, permit):
        if origin != "AGENT" or permit is None:
            raise ValueError("Cổng này chỉ dành cho lượt hội thoại đã được cấp phép.")
        try:
            wanted = Criteria.model_validate(
                {k: v for k, v in criteria.items() if not isinstance(v, str) or v.strip()}
            )
        except ValidationError:
            raise AssistantError(
                "INVALID_CRITERIA", "Điều kiện tìm không hợp lệ.", 422
            ) from None
        try:
            with self.service.connect() as db:
                # PARTIAL chỉ để hiển thị; ProposalService vẫn đòi đồng ý trước khi dùng.
                found = self.service.for_agent(db, owner_id, wanted, allow_partial=True)
        except Failure as failure:
            raise AssistantError(
                failure.code, str(failure), failure.status, failure.retryable
            ) from None
        return SearchResult(
            found["status"],
            tuple(UUID(photo) for photo in found["photoIds"]),
            tuple(found["missing"]),
        )


def translator(gateway):
    def translate(text):
        try:
            return gateway.translateDescription(text)
        except LlmError as error:
            raise Failure(error.code, error.message, 503, error.retryable) from None

    return translate


def _plain(value):
    value = unicodedata.normalize("NFD", value.casefold()).replace("đ", "d")
    return " ".join("".join(c for c in value if not unicodedata.combining(c)).split())


class ProvinceCatalog:
    """Danh mục 34 tỉnh/thành đang dùng để lọc ảnh; tên đổi được về mã."""

    def __init__(self, path=PROVINCE_CATALOG):
        rows = json.loads(path.read_text(encoding="utf-8"))["provinces"]
        self.items = tuple(sorted((row["provinceCode"], row["name"]) for row in rows))
        self._codes = {code for code, _ in self.items}
        self._names = {_plain(name): code for code, name in self.items}

    def resolve(self, value):
        """Mã giữ nguyên, tên đổi thành mã; giá trị lạ giữ nguyên để validate từ chối."""
        if value is None or value.strip() in self._codes:
            return value.strip() if value else value
        name = _plain(value)
        for prefix in ("thanh pho ", "tinh ", "tp. ", "tp "):
            name = name.removeprefix(prefix)
        return self._names.get(name, value)

    def validate(self, criteria):
        code = criteria.get("provinceCode")
        if code is not None and code not in self._codes:
            raise ValueError("Tỉnh/thành không có trong danh mục.")


class ProvinceAwareParser:
    """Đổi tên tỉnh LLM trả về thành mã trong danh mục trước khi AgentService kiểm tra."""

    def __init__(self, parser, provinces):
        self.parser, self.provinces = parser, provinces

    def parse(self, context):
        intent = self.parser.parse(context)
        value = intent.model_dump()
        for change in value["criteriaChanges"]:
            if change["field"] == "provinceCode":
                change["value"] = self.provinces.resolve(change["value"])
        return ParsedIntent.model_validate(value)


class EstimatedTokenCounter:
    """Ước lượng 2 byte UTF-8 mỗi token, cao hơn mức thường gặp của tiếng Việt và UUID.

    Giới hạn 4.000 token là ngân sách ngữ cảnh, không phải giới hạn cứng của model, nên ước lượng
    là đủ và không phải tải bộ tokenizer khi khởi động.
    """

    def count(self, text):
        return math.ceil(len(text.encode("utf-8")) / 2)


class UnconfiguredStorage:
    """Chưa có cấu hình Supabase: thao tác tệp trả 503, các module khác vẫn chạy."""

    def put(self, key, data, content_type):
        raise StorageError("Chưa cấu hình Storage.")

    def delete(self, key):
        return False

    def sign(self, key, ttl_seconds):
        raise storage_unavailable("Chưa cấu hình Storage.")


class UnconfiguredLlm:
    def _fail(self, *_):
        raise LlmError("LLM_NOT_CONFIGURED", "Máy chủ chưa cấu hình dịch vụ LLM.")

    parseIntent = translateDescription = _fail

    def close(self):
        pass
