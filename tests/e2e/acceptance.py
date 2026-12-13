"""Chạy 25 ca của Template3 §6 qua HTTP trên local_stack.py và ghi kết quả quan sát được.

Mỗi ca kiểm điều kiện đạt và ghi kết quả quan sát. Với encoder màu, các ca PE-Core giữ trạng thái chờ.
Dùng --model-url cùng stack PE-Core để kiểm đúng revision, kết quả xếp hạng và bộ đếm token.
TC-U002-04 và TC-U002-05 chỉ có ý nghĩa trên giao diện: chạy tay trên emulator, ghi quan sát vào
evidence/local-stack/ui.json và script đưa nguyên văn vào kết quả.

Dùng cùng ba biến môi trường với local_stack.py:
    python tests/e2e/acceptance.py --base http://localhost:8000/v1 --storage demo/private/local-stack
"""

import argparse
import hashlib
import io
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import httpx
import psycopg
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "demo/fixtures/images"
OUTPUT = ROOT / "reports/Template3/evidence/local-stack"
VN = timezone(timedelta(hours=7))
PE_CORE = "Chờ PE-Core"
UI_ONLY = "Chạy trên emulator"
CASES = []


def case(code, title, context, data, expected, steps, *, needs=None):
    def register(function):
        spec = dict(id=code, title=title, context=context, input=data, expected=expected, steps=steps)
        CASES.append((spec, needs, function))
        return function

    return register


class Mismatch(AssertionError):
    pass


def check(ok, message):
    if not ok:
        raise Mismatch(message)


def photo(color=(50, 110, 200)):
    """JPEG hợp lệ, mỗi lần gọi ra một tệp khác byte."""
    image = Image.new("RGB", (320, 240), color)
    image.paste(tuple(uuid4().bytes[:3]), (0, 0, 16, 16))
    buffer = io.BytesIO()
    image.save(buffer, "JPEG")
    return buffer.getvalue()


def sample(path):
    return (IMAGES / path).read_bytes()


def unique(prefix):
    return f"{prefix} {uuid4().hex[:6]}"


def code(reply):
    return f"HTTP {reply.status_code} {reply.json().get('code', '')}".strip()


class Env:
    def __init__(self, base, database, storage, model_url=None):
        self.http = httpx.Client(base_url=base.rstrip("/") + "/", timeout=60)
        self.db = psycopg.connect(database, autocommit=True, options="-c search_path=public,extensions")
        self.storage = storage
        self.passwords = {w: os.environ[f"DEMO_ACCOUNT_{w.upper()}_PASSWORD"] for w in "ab"}
        self.tokens = {}
        self.sample_ids = {}
        self.model_url = model_url

    def login(self, who, password=None, email=None):
        body = {"email": email or f"demo.{who}@example.com", "password": password or self.passwords[who]}
        return self.http.post("auth/login", json=body)

    def call(self, method, path, who="a", **kwargs):
        """Gặp giới hạn 10 lượt/phút thì chờ rồi gửi lại; lượt bị từ chối không giữ mã yêu cầu."""
        if who not in self.tokens:
            self.tokens[who] = self.login(who).json()["accessToken"]
        headers = {"Authorization": "Bearer " + self.tokens[who], **kwargs.pop("headers", {})}
        while True:
            reply = self.http.request(method, path, headers=headers, **kwargs)
            if reply.status_code != 429:
                return reply
            time.sleep(int(reply.headers.get("Retry-After", 1)) + 0.5)

    def get(self, path, who="a", **params):
        return self.call("GET", path, who, params=params).json()

    def post(self, path, who="a", **body):
        return self.call("POST", path, who, json={"requestId": str(uuid4()), **body})

    def reserve(self, files, who="a"):
        items = [dict(itemId=str(uuid4()), name=name, sizeBytes=size) for name, size in files]
        request_id = str(uuid4())
        return request_id, items, self.post("uploads", who, requestId=request_id, items=items)

    def put(self, request_id, item, content, who="a"):
        media = "image/png" if content.startswith(b"\x89PNG") else "image/jpeg"
        path = f"uploads/{request_id}/items/{item['itemId']}"
        return self.call("PUT", path, who, content=content, headers={"Content-Type": media})

    def upload(self, *files, who="a", wait=False):
        request_id, items, reply = self.reserve([(name, len(content)) for name, content in files], who)
        check(reply.status_code < 300, "Giữ chỗ: " + code(reply))
        ids = []
        for item, (_, content) in zip(items, files, strict=True):
            sent = self.put(request_id, item, content, who)
            check(sent.status_code == 200, "Tải ảnh: " + code(sent))
            ids.append(sent.json()["photo"]["photoId"])
        if wait:
            self.wait_analyzed(ids)
        return ids

    def prepared_sample(self, path):
        if path not in self.sample_ids:
            data = sample(path)
            saved = self.db.execute(
                "SELECT p.photo_id FROM upload_items i JOIN photos p ON p.photo_id=i.photo_id"
                " JOIN users u ON u.user_id=p.owner_id WHERE u.email=%s AND p.lifecycle='ACTIVE'"
                " AND i.content_sha256=%s LIMIT 1",
                ("demo.a@example.com", hashlib.sha256(data).hexdigest()),
            ).fetchone()
            if saved:
                photo_id = str(saved[0])
                self.wait_analyzed([photo_id])
            else:
                (photo_id,) = self.upload((Path(path).name, data), wait=True)
            self.sample_ids[path] = photo_id
        return self.sample_ids[path]

    def wait_analyzed(self, ids):
        deadline = time.monotonic() + 900
        for photo_id in ids:
            while True:
                row = self.get("photos/" + photo_id)
                states = {row[k] for k in ("metadataStatus", "ocrStatus", "embeddingStatus")}
                check("FAILED" not in states, f"Worker báo lỗi với {row['name']}")
                if states == {"SUCCEEDED"}:
                    break
                check(time.monotonic() < deadline, "Worker quá 15 phút")
                time.sleep(2)

    def used(self):
        return self.get("me/quota")["usedBytes"]

    def count(self, table):
        return self.db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

    def search(self, **criteria):
        return self.post("searches", criteria=criteria)

    def found(self, **criteria):
        reply = self.search(**criteria)
        check(reply.status_code == 200, "Tìm: " + code(reply))
        page = reply.json()
        ids = [x["photoId"] for x in page["items"]]
        while page["nextOffset"] is not None:
            page = self.get("searches/" + page["searchId"], offset=page["nextOffset"])
            ids += [x["photoId"] for x in page["items"]]
        return ids

    def propose(self, name, photos):
        conversation = self.post("conversations").json()["conversationId"]
        text = f"Tạo album {name} từ các ảnh đã chọn"
        turn = self.post(f"conversations/{conversation}/messages", text=text, selectedPhotoIds=photos).json()
        check(turn.get("proposal"), "Trợ lý chưa lập đề xuất: " + str(turn)[:200])
        return turn["proposal"]

    def confirm(self, proposal, request_id=None):
        path = f"proposals/{proposal['proposalId']}/confirm"
        return self.post(path, requestId=request_id or str(uuid4()), version=proposal["version"])


# --- U002 Đăng nhập email ---------------------------------------------------------------------


@case(
    "TC-U002-01",
    "Đăng nhập đúng tài khoản A",
    "Tài khoản A và B đã được tạo; B vừa tải một ảnh.",
    "Email và mật khẩu đúng của A.",
    "Cấp phiên mới; thư viện mở ra là của A, không có ảnh của B.",
    "B tải một ảnh → đăng nhập A → đọc /me → mở toàn bộ thư viện và đối chiếu.",
)
def login_ok(env):
    (of_b,) = env.upload(("b.jpg", photo()), who="b")
    reply = env.login("a")
    check(reply.status_code == 200, code(reply))
    env.tokens["a"] = reply.json()["accessToken"]
    me, seen, page = env.get("me"), [], env.get("photos")
    seen += [x["photoId"] for x in page["items"]]
    while page["nextCursor"]:
        page = env.get("photos", cursor=page["nextCursor"])
        seen += [x["photoId"] for x in page["items"]]
    check(me["email"] == "demo.a@example.com" and of_b not in seen, "Thư viện lẫn ảnh của B")
    return f"HTTP 200; /me là {me['displayName']}; thư viện có {len(seen)} ảnh, không có ảnh của B."


@case(
    "TC-U002-02",
    "Sai mật khẩu",
    "Tài khoản A tồn tại.",
    "Email đúng của A, mật khẩu sai.",
    "Báo “Email hoặc mật khẩu không đúng”; không cấp phiên.",
    "Đếm phiên trong CSDL → đăng nhập với mật khẩu sai → đếm lại.",
)
def login_wrong_password(env):
    before = env.count("sessions")
    reply = env.login("a", password="SaiMatKhau2026")
    check(reply.status_code == 401 and "accessToken" not in reply.json(), code(reply))
    check(env.count("sessions") == before, "Có phiên mới")
    return f"{code(reply)}: “{reply.json()['message']}”; số phiên không đổi."


@case(
    "TC-U002-03",
    "Email chưa đăng ký",
    "Không có tài khoản nào dùng email thử.",
    "Email lạ, mật khẩu bất kỳ.",
    "Cùng mã lỗi và thông báo với ca sai mật khẩu; không tạo người dùng.",
    "Đăng nhập bằng email lạ → so phản hồi với ca sai mật khẩu → đếm người dùng.",
)
def login_unknown(env):
    users = env.count("users")
    unknown = env.login("a", email=f"khong-co-{uuid4().hex[:8]}@example.com")
    wrong = env.login("a", password="SaiMatKhau2026")
    same = (unknown.status_code, unknown.json()) == (wrong.status_code, wrong.json())
    check(same, "Phản hồi khác nhau làm lộ email đã đăng ký")
    check(env.count("users") == users, "Có người dùng mới")
    return f"{code(unknown)}, nội dung giống hệt ca sai mật khẩu; số người dùng không đổi."


@case(
    "TC-U002-04",
    "Bỏ trống trường bắt buộc",
    "Ứng dụng ở màn hình đăng nhập.",
    "Để trống cả hai trường; sau đó chỉ điền email.",
    "Chỉ ra trường cần bổ sung và không gửi yêu cầu đăng nhập.",
    "Bấm Đăng nhập khi để trống → đọc thông báo tại từng trường → điền email, bấm lại.",
    needs=UI_ONLY,
)
@case(
    "TC-U002-05",
    "Mất mạng trước khi nhận phản hồi đăng nhập",
    "Ứng dụng ở màn hình đăng nhập; đường tới máy chủ bị ngắt.",
    "Email và mật khẩu đúng của A.",
    "Báo mất kết nối, cho thử lại, không mở thư viện; có mạng lại thì đăng nhập được.",
    "Ngắt kết nối → Đăng nhập → đọc thông báo → nối lại → bấm Đăng nhập lần nữa.",
    needs=UI_ONLY,
)
def on_screen(env):
    raise NotImplementedError


# --- U006 Tải ảnh lên -------------------------------------------------------------------------


@case(
    "TC-U006-01",
    "Tải một JPEG hợp lệ",
    "A đã đăng nhập, còn hạn mức.",
    "Một tệp JPEG hợp lệ tạo ngay trước khi chạy.",
    "Lưu một ảnh; dung lượng đã dùng tăng đúng số byte; tải về đúng byte gốc.",
    "Ghi hạn mức → tải ảnh → ghi lại hạn mức → mở URL ký và so byte.",
)
def upload_ok(env):
    content, before = photo(), env.used()
    (photo_id,) = env.upload(("bien.jpg", content))
    grown = env.used() - before
    same = httpx.get(env.get(f"photos/{photo_id}/url")["url"]).content == content
    check(grown == len(content) and same, f"Tăng {grown}, tệp {len(content)} byte, khớp byte: {same}")
    return f"Đã dùng tăng {grown} byte, bằng kích thước tệp; byte tải về khớp bản gốc."


@case(
    "TC-U006-02",
    "Tệp đuôi JPG bị hỏng",
    "A đã đăng nhập, còn hạn mức.",
    "`demo/fixtures/images/invalid/corrupt.jpg`.",
    "Báo lỗi ở mục đó; không có ảnh hoàn tất; dung lượng đã dùng không đổi.",
    "Ghi dung lượng và số ảnh → giữ chỗ, gửi tệp hỏng → đọc lại.",
)
def upload_corrupt(env):
    content, before = sample("invalid/corrupt.jpg"), (env.used(), env.count("photos"))
    request_id, items, _ = env.reserve([("corrupt.jpg", len(content))])
    reply = env.put(request_id, items[0], content)
    check(400 <= reply.status_code < 500, code(reply))
    check((env.used(), env.count("photos")) == before, "Số ảnh hoặc dung lượng thay đổi")
    return f"{code(reply)}: “{reply.json()['message']}”; số ảnh và dung lượng đã dùng không đổi."


@case(
    "TC-U006-03",
    "Hai ảnh cùng tên",
    "A đã đăng nhập; tên thử chưa có trong thư viện.",
    "Hai JPEG khác byte, cùng tên.",
    "Hai mã ảnh khác nhau; ảnh sau có “ (1)” trước đuôi; dung lượng tăng bằng tổng hai tệp.",
    "Tải lần lượt hai tệp cùng tên → đọc tên, mã ảnh và dung lượng.",
)
def upload_same_name(env):
    stem, contents, before = unique("bien"), (photo(), photo((240, 140, 40))), env.used()
    ids = [env.upload((stem + ".jpg", content))[0] for content in contents]
    names = [env.get("photos/" + photo_id)["name"] for photo_id in ids]
    grown = env.used() - before
    check(len(set(ids)) == 2 and names == [stem + ".jpg", stem + " (1).jpg"], f"Tên: {names}")
    check(grown == sum(map(len, contents)), f"Dung lượng tăng {grown}")
    return f"Hai mã khác nhau; tên “{names[0]}” và “{names[1]}”; dung lượng tăng {grown} byte, bằng tổng hai tệp."


@case(
    "TC-U006-04",
    "Hai yêu cầu đồng thời vượt phần còn lại",
    "B đã đăng nhập; phần còn lại đủ cho một lô, không đủ cho hai.",
    "Hai lô gửi cùng lúc, mỗi lô chiếm khoảng 60% phần còn lại.",
    "Một lô được nhận, lô kia bị từ chối; đã dùng + giữ chỗ không vượt hạn mức.",
    "Đọc hạn mức → hai luồng giữ chỗ cùng lúc → đọc lại hạn mức.",
)
def upload_race(env):
    share, largest = int(env.get("me/quota", "b")["availableBytes"] * 0.6), 20 * 1024 * 1024
    sizes = [largest] * (share // largest) + [share % largest or 1]
    files = [(f"nghiem-thu-{i}.jpg", size) for i, size in enumerate(sizes)]
    with ThreadPoolExecutor(2) as threads:
        replies = [r[2] for r in threads.map(lambda _: env.reserve(files, "b"), range(2))]
    after = env.get("me/quota", "b")
    # Hai lô này không gửi byte; bỏ phần giữ chỗ để lượt chạy sau bắt đầu như cũ.
    env.db.execute("DELETE FROM upload_items WHERE status = 'RESERVED' AND stored_name LIKE 'nghiem-thu-%'")
    statuses, total = sorted(r.status_code for r in replies), after["usedBytes"] + after["reservedBytes"]
    check(statuses[0] < 300 and statuses[1] == 507, f"Mã trả về {statuses}")
    check(total <= after["limitBytes"], f"{total} > {after['limitBytes']}")
    return f"HTTP {statuses[0]} và {statuses[1]}; đã dùng + giữ chỗ = {total} ≤ {after['limitBytes']} byte."


@case(
    "TC-U006-05",
    "Một mục trong lô lỗi tạm thời rồi thử lại",
    "A đã đăng nhập; nơi lưu tệp được cấu hình lỗi đúng một lần khi ghi mục hai.",
    "Lô gồm hai JPEG.",
    "Mục một giữ nguyên mã ảnh; thử lại mục hai thành công; mỗi ảnh chỉ tính dung lượng một lần.",
    "Giữ chỗ → gửi mục một → gửi mục hai khi bị lỗi → gửi lại cả hai mục.",
)
def upload_retry(env):
    contents, before = (photo(), photo((50, 140, 60))), env.used()
    request_id, items, _ = env.reserve([(f"lo-{i}.jpg", len(c)) for i, c in enumerate(contents)])
    first = env.put(request_id, items[0], contents[0]).json()["photo"]["photoId"]
    (env.storage / "fail-next-put").touch()
    failed = env.put(request_id, items[1], contents[1])
    check(failed.status_code == 503 and failed.json()["retryable"], "Mục hai: " + code(failed))
    second, again = (env.put(request_id, items[i], contents[i]) for i in (1, 0))
    check(second.status_code == 200, "Thử lại mục hai: " + code(second))
    check(again.json()["photo"]["photoId"] == first, "Mục một đổi mã ảnh")
    grown = env.used() - before
    check(grown == sum(map(len, contents)), f"Dung lượng tăng {grown}")
    return f"Mục hai: {code(failed)}, gửi lại được HTTP 200; mục một giữ mã cũ; dung lượng tăng {grown} byte, bằng tổng hai tệp."


# --- U011 Tạo album trực tiếp -----------------------------------------------------------------


@case(
    "TC-U011-01",
    "Tạo album với ảnh của mình",
    "A có hai ảnh.",
    "Tên chưa dùng và hai mã ảnh của A.",
    "Một album đúng tên, đúng hai ảnh đã chọn; dung lượng không đổi.",
    "Tải hai ảnh → ghi dung lượng → tạo album → mở album.",
)
def album_ok(env):
    photos, name = env.upload(("a1.jpg", photo()), ("a2.jpg", photo())), unique("Du lịch")
    before = env.used()
    reply = env.post("albums", name=name, photoIds=photos)
    check(reply.status_code == 201, code(reply))
    album = env.get("albums/" + reply.json()["album"]["albumId"])
    # Hai ảnh thêm cùng lúc có thứ tự phụ theo mã ảnh (T2 §4.2.10), không theo thứ tự chọn.
    check((album["name"], sorted(album["photoIds"])) == (name, sorted(photos)), str(album)[:200])
    check(env.used() == before, "Dung lượng thay đổi")
    return "HTTP 201; album đúng tên, đúng 2 ảnh đã chọn; dung lượng không đổi."


@case(
    "TC-U011-02",
    "Tên chỉ có khoảng trắng",
    "A đã đăng nhập.",
    "Tên gồm ba dấu cách.",
    "Từ chối tên; không tạo album.",
    "Đếm album → gửi tên toàn khoảng trắng → đếm lại.",
)
def album_blank(env):
    before = env.count("albums")
    reply = env.post("albums", name="   ")
    check(400 <= reply.status_code < 500 and env.count("albums") == before, code(reply))
    return f"{code(reply)}: “{reply.json()['message']}”; số album không đổi."


@case(
    "TC-U011-03",
    "Trùng tên sau khi bỏ khoảng trắng",
    "A có sẵn một album.",
    "Cùng tên, thêm dấu cách ở đầu và cuối.",
    "Báo trùng tên; không tạo album thứ hai.",
    "Tạo album → gửi tên có khoảng trắng thừa bằng mã yêu cầu mới → đếm album.",
)
def album_duplicate(env):
    name = unique("Gia đình")
    check(env.post("albums", name=name).status_code == 201, "Không tạo được album đầu")
    before = env.count("albums")
    reply = env.post("albums", name=f"  {name} ")
    check(reply.status_code == 409 and env.count("albums") == before, code(reply))
    return f"{code(reply)}: “{reply.json()['message']}”; số album không đổi."


@case(
    "TC-U011-04",
    "Chọn lẫn ảnh của tài khoản khác",
    "A và B mỗi người có một ảnh.",
    "Danh sách gồm ảnh của A và ảnh của B.",
    "Từ chối; không có album hay liên kết dở dang; không lộ ảnh thuộc ai.",
    "Tải ảnh cho A và B → A tạo album với cả hai mã → so với mã không tồn tại → đếm.",
)
def album_foreign(env):
    mine, other = env.upload(("a.jpg", photo())), env.upload(("b.jpg", photo()), who="b")
    before = env.count("albums"), env.count("album_photos")
    reply = env.post("albums", name=unique("Lẫn"), photoIds=mine + other)
    unknown = env.post("albums", name=unique("Lẫn"), photoIds=mine + [str(uuid4())])
    check(reply.status_code == 404 and reply.json() == unknown.json(), code(reply))
    check((env.count("albums"), env.count("album_photos")) == before, "Có dữ liệu ghi dở")
    return f"{code(reply)}, giống hệt phản hồi với mã ảnh không tồn tại; không thêm album hay liên kết."


@case(
    "TC-U011-05",
    "Mất phản hồi sau khi đã tạo, gửi lại cùng mã",
    "A đã đăng nhập; phản hồi lần đầu bị bỏ.",
    "Cùng mã yêu cầu và cùng nội dung, gửi hai lần.",
    "Cùng một album; không có album thứ hai.",
    "Gửi yêu cầu, bỏ phản hồi → gửi lại nguyên yêu cầu → đếm album.",
)
def album_replay(env):
    body, before = {"requestId": str(uuid4()), "name": unique("Mạng yếu")}, env.count("albums")
    first, again = env.post("albums", **body), env.post("albums", **body)
    check(first.status_code == 201 and first.json() == again.json(), code(again))
    check(env.count("albums") == before + 1, "Sai số album")
    return "Hai lần trả cùng một album; số album tăng đúng 1."


# --- U016 Tìm kiếm trực tiếp ------------------------------------------------------------------


@case(
    "TC-U016-01",
    "Tìm bằng mô tả tiếng Việt",
    "A có ảnh biển Nha Trang và ảnh thác Datanla đã phân tích xong.",
    "Mô tả “biển”.",
    "Trả ảnh biển; nếu ảnh thác vượt ngưỡng thì ảnh biển phải xếp trước.",
    "Tải hai ảnh thật → chờ worker → tìm → ghi hạng từng ảnh.",
    needs=PE_CORE,
)
def search_content(env):
    names = ("bien_nha_trang.jpg", "thac_datanla.jpg")
    sea, fall = (env.prepared_sample("natural/" + name) for name in names)
    ids = env.found(contentText="biển")
    check(sea in ids and (fall not in ids or ids.index(sea) < ids.index(fall)), f"{len(ids)} kết quả")
    if env.model_url:
        from services.model.encoder import MODEL, REVISION
        stamps = env.db.execute(
            "SELECT model_name, model_version FROM photos WHERE photo_id IN (%s,%s)",
            (sea, fall),
        ).fetchall()
        check(stamps == [(MODEL, REVISION)] * 2, "Hai ảnh chưa được lập chỉ mục bằng đúng PE-Core")
    other = "không có trong kết quả" if fall not in ids else f"hạng {ids.index(fall) + 1}"
    return f"Ảnh biển hạng {ids.index(sea) + 1}/{len(ids)}; ảnh thác {other}."


@case(
    "TC-U016-02",
    "Chữ tiếng Việt kết hợp tỉnh và ngày",
    "A có ảnh chữ “ĐÀ LẠT 2026” không GPS và ảnh biển có GPS ở Khánh Hòa, chụp ngày 27/01/2024.",
    "Từ khóa “Đà Lạt”; rồi tỉnh Khánh Hòa với ngày chụp 27/01/2024; rồi cả hai.",
    "Mỗi bộ lọc chỉ trả ảnh thỏa điều kiện; khi kết hợp không tự bỏ điều kiện nào.",
    "Tải hai ảnh → tìm riêng và kết hợp → thêm ảnh có chữ, tọa độ và ngày chụp → kiểm tra giao dương.",
)
def search_filters(env):
    text = env.prepared_sample("controlled/ocr_vietnamese_lines.png")
    sea = env.prepared_sample("natural/bien_nha_trang.jpg")
    place = dict(provinceCode="56", timeType="CAPTURED", dateFrom="2024-01-27", dateTo="2024-01-27")
    by_text, by_place = env.found(ocrKeyword="Đà Lạt"), env.found(**place)
    both = env.found(ocrKeyword="Đà Lạt", **place)
    check(text in by_text and sea not in by_text, "Lọc chữ sai")
    check(sea in by_place and text not in by_place, "Lọc tỉnh và ngày sai")
    check(both == [], f"Kết hợp trả {len(both)} ảnh")
    combined = io.BytesIO()
    with Image.open(IMAGES / "controlled/ocr_vietnamese_lines.png") as image, Image.open(
        IMAGES / "natural/bien_nha_trang.jpg"
    ) as metadata:
        image.convert("RGB").save(combined, "JPEG", quality=96, exif=metadata.getexif().tobytes())
    (match,) = env.upload(("chu-co-gps.jpg", combined.getvalue()), wait=True)
    hits = env.found(ocrKeyword="Đà Lạt", **place)
    check(hits == [match], f"Phải trả đúng ảnh có chữ, tỉnh và ngày, thực tế {hits}")
    return "Từng bộ lọc trả đúng ảnh. Khi chưa có ảnh đủ ba điều kiện, kết quả rỗng. Sau khi tải ảnh có cả chữ, tỉnh và ngày, chỉ trả đúng ảnh vừa tải."


@case(
    "TC-U016-03",
    "Lọc ngày chụp với ảnh thiếu EXIF",
    "A có ảnh không có EXIF, vừa tải hôm nay.",
    "Ngày hôm nay, lần lượt theo ngày tải lên và theo ngày chụp.",
    "Có trong kết quả theo ngày tải lên; bị loại khi lọc theo ngày chụp.",
    "Tải ảnh thiếu EXIF → chờ worker → tìm theo hai loại ngày.",
)
def search_missing_exif(env):
    (bare,) = env.upload(("khong-exif.jpg", sample("controlled/missing_exif.jpg")), wait=True)
    today = datetime.now(VN).date().isoformat()
    check(bare in env.found(dateFrom=today, dateTo=today), "Thiếu trong kết quả ngày tải lên")
    captured = env.found(timeType="CAPTURED", dateFrom=today, dateTo=today)
    check(bare not in captured, "Có trong kết quả ngày chụp")
    return "Có trong kết quả theo ngày tải lên, không có trong kết quả theo ngày chụp."


@case(
    "TC-U016-04",
    "Mô tả vượt 32 token sau khi dịch",
    "Dịch vụ mô hình đang chạy.",
    "Mô tả 32 token và 33 token.",
    "32 token được nhận; 33 token bị yêu cầu rút gọn, không tự cắt.",
    "Tìm với hai mô tả → so phản hồi.",
    needs=PE_CORE,
)
def search_tokens(env):
    ok, long = (env.search(contentText=" ".join(["biển"] * words)) for words in (30, 31))
    check(
        ok.status_code == 200 and long.status_code == 422 and long.json().get("code") == "QUERY_TOO_LONG",
        f"{code(ok)} / {code(long)}",
    )
    counter = "bộ đếm thay thế"
    if env.model_url:
        from services.model.encoder import REVISION
        for words, expected in ((30, 32), (31, 33)):
            response = httpx.post(env.model_url.rstrip("/") + "/tokenize", json={"text": " ".join(["beach"] * words)})
            response.raise_for_status()
            output = response.json()
            check(output["revision"] == REVISION and output["tokenCount"] == expected, "Sai revision hoặc số token")
        counter = "tokenizer PE-Core"
    return f"Theo {counter}: 32 token HTTP 200; 33 token {code(long)}: “{long.json()['message']}”."


@case(
    "TC-U016-05",
    "Không có ảnh phù hợp",
    "A có ảnh đã phân tích; không ảnh nào có chữ cần tìm.",
    "Một chuỗi ngẫu nhiên làm từ khóa chữ.",
    "Kết quả rỗng hợp lệ, không phải lỗi dịch vụ.",
    "Tìm bằng chuỗi ngẫu nhiên → đọc trạng thái.",
)
def search_empty(env):
    reply = env.search(ocrKeyword=uuid4().hex)
    check(reply.status_code == 200, code(reply))
    check((reply.json()["status"], reply.json()["total"]) == ("EMPTY", 0), reply.text[:200])
    return "HTTP 200, trạng thái EMPTY, 0 ảnh."


# --- U018 Tạo album qua tác nhân --------------------------------------------------------------


@case(
    "TC-U018-01",
    "Xác nhận phiên bản hiện hành",
    "A có hai ảnh và một đề xuất đang chờ.",
    "Câu “Tạo album … từ các ảnh đã chọn” cùng hai ảnh đã chọn.",
    "Trước xác nhận không có album; sau xác nhận có đúng album và danh sách đã duyệt.",
    "Nhắn trợ lý → đếm album → xác nhận → mở album.",
)
def agent_confirm(env):
    photos, name = env.upload(("1.jpg", photo()), ("2.jpg", photo())), unique("Hè")
    before, proposal = env.count("albums"), env.propose(name, photos)
    check(env.count("albums") == before, "Ghi album trước khi xác nhận")
    done = env.confirm(proposal).json()
    check(done["status"] == "SUCCEEDED", str(done)[:200])
    album = env.get("albums/" + done["resultRef"])
    check((album["name"], album["photoIds"]) == (name, photos), str(album)[:200])
    return "Trước xác nhận: không có album mới. Sau xác nhận: SUCCEEDED, đúng tên và 2 ảnh đã duyệt."


@case(
    "TC-U018-02",
    "Hủy đề xuất",
    "A có đề xuất đang chờ.",
    "Hủy đúng phiên bản; sau đó thử xác nhận.",
    "Không có album mới; đề xuất đã hủy không xác nhận được nữa.",
    "Lập đề xuất → hủy → thử xác nhận → đếm album.",
)
def agent_cancel(env):
    before, proposal = env.count("albums"), env.propose(unique("Hủy"), env.upload(("1.jpg", photo())))
    path = f"proposals/{proposal['proposalId']}/cancel"
    cancelled = env.post(path, expectedVersion=proposal["version"]).json()
    late = env.confirm(proposal)
    check(cancelled["status"] == "CANCELLED" and late.status_code == 409, code(late))
    check(env.count("albums") == before, "Có album mới")
    return f"Đề xuất CANCELLED; xác nhận sau đó bị từ chối ({code(late)}); không có album mới."


@case(
    "TC-U018-03",
    "Sửa danh sách rồi xác nhận phiên bản cũ",
    "A có đề xuất phiên bản 1 gồm hai ảnh.",
    "Sửa còn một ảnh; xác nhận phiên bản 1 rồi phiên bản 2.",
    "Phiên bản 1 bị từ chối; phiên bản 2 tạo album chỉ có ảnh đã giữ.",
    "Lập đề xuất → sửa → xác nhận bản cũ → xác nhận bản mới → mở album.",
)
def agent_stale(env):
    photos, before = env.upload(("1.jpg", photo()), ("2.jpg", photo())), env.count("albums")
    proposal = env.propose(unique("Sửa"), photos)
    change = dict(requestId=str(uuid4()), expectedVersion=1, photoIds=photos[:1])
    edited = env.call("PATCH", "proposals/" + proposal["proposalId"], json=change).json()
    old = env.confirm(proposal)
    check(edited["version"] == 2 and old.status_code == 409, code(old))
    check(env.count("albums") == before, "Bản cũ đã tạo album")
    album = env.get("albums/" + env.confirm(edited).json()["resultRef"])
    check(album["photoIds"] == photos[:1], str(album)[:200])
    return f"Phiên bản 1 bị từ chối ({code(old)}), chưa có album. Phiên bản 2: album có đúng 1 ảnh đã giữ."


@case(
    "TC-U018-04",
    "Lỗi tạm thời ở một ảnh sau khi tạo album",
    "Cơ sở dữ liệu được cấu hình lỗi khi thêm ảnh thứ hai.",
    "Đề xuất hai ảnh; sau đó thử lại bằng mã yêu cầu gốc.",
    "Trả PARTIAL và giữ ảnh đã thêm; thử lại thêm ảnh còn thiếu vào đúng album đó.",
    "Gắn lỗi → xác nhận → gỡ lỗi → thử lại → đếm album và ảnh.",
)
def agent_partial(env):
    photos, before = env.upload(("1.jpg", photo()), ("2.jpg", photo())), env.count("albums")
    proposal, request_id = env.propose(unique("Một phần"), photos), str(uuid4())
    env.db.execute(
        f"""CREATE FUNCTION acceptance_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN
            IF NEW.photo_id = '{photos[1]}' THEN
                RAISE EXCEPTION 'acceptance fault' USING ERRCODE = '40001';
            END IF;
            RETURN NEW; END $$;
        CREATE TRIGGER acceptance_fault BEFORE INSERT ON album_photos
        FOR EACH ROW EXECUTE FUNCTION acceptance_fault()"""
    )
    try:
        partial = env.confirm(proposal, request_id).json()
    finally:
        env.db.execute("DROP FUNCTION acceptance_fault CASCADE")
    states = [item["status"] for item in partial["items"]]
    check((partial["status"], states) == ("PARTIAL", ["SUCCEEDED", "FAILED"]), str(partial)[:200])
    done = env.post(f"assistant/requests/{request_id}/retry", requestId=request_id).json()
    check((done["status"], done["resultRef"]) == ("SUCCEEDED", partial["resultRef"]), str(done)[:200])
    check(env.get("albums/" + done["resultRef"])["photoIds"] == photos, "Album thiếu ảnh")
    check(env.count("albums") == before + 1, "Có album thứ hai")
    return "PARTIAL: ảnh 1 xong, ảnh 2 lỗi. Thử lại: SUCCEEDED, cùng album, đủ 2 ảnh; số album tăng đúng 1."


@case(
    "TC-U018-05",
    "Mất phản hồi xác nhận, gửi lại và bấm hai lần",
    "A có đề xuất đang chờ; phản hồi đầu tiên bị bỏ.",
    "Hai xác nhận đồng thời khác mã yêu cầu, rồi gửi lại mã đầu tiên.",
    "Mọi mã đều trỏ về một yêu cầu chính thức; chỉ có một album.",
    "Hai luồng xác nhận cùng lúc → tra từng mã → gửi lại → đếm album.",
)
def agent_double(env):
    before, proposal = env.count("albums"), env.propose(unique("Hai lần"), env.upload(("1.jpg", photo())))
    ids = [str(uuid4()), str(uuid4())]
    with ThreadPoolExecutor(2) as threads:
        list(threads.map(lambda request_id: env.confirm(proposal, request_id), ids))
    looked_up = [env.get("requests/" + request_id) for request_id in ids]
    again = env.confirm(proposal, ids[0]).json()
    check(looked_up[0] == looked_up[1] == again, str(looked_up)[:300])
    check(again["status"] == "SUCCEEDED" and env.count("albums") == before + 1, str(again)[:200])
    return "Hai mã tra ra cùng yêu cầu và cùng album, SUCCEEDED; gửi lại không đổi; số album tăng đúng 1."


# --- Chạy và ghi ------------------------------------------------------------------------------


def run(env, evidence_dir=OUTPUT):
    ui_file = evidence_dir / "ui.json"
    ui = json.loads(ui_file.read_text(encoding="utf-8")) if ui_file.is_file() else {}
    results = []
    for spec, needs, function in sorted(CASES, key=lambda item: item[0]["id"]):
        if needs == UI_ONLY:
            row = spec | ui.get(spec["id"], {"actual": "Chưa chạy.", "result": "Chưa chạy"})
        else:
            started = datetime.now(VN)
            try:
                observed = {"actual": function(env), "result": "Passed" if needs == PE_CORE and env.model_url else (needs or "Passed")}
            except Exception as error:  # noqa: BLE001 - một ca hỏng không chặn các ca sau.
                observed = {"actual": f"{type(error).__name__}: {error}"[:500], "result": "Failed"}
            row = spec | observed | {"ranAt": started.isoformat(timespec="seconds")}
        results.append(row)
        print(f"{row['id']}  {row['result']:<12} {row['actual']}", flush=True)
    return results


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--base", default="http://localhost:8000/v1")
    parser.add_argument("--storage", type=Path, default=ROOT / "demo/private/local-stack")
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Thư mục kết quả của lần chạy")
    parser.add_argument("--model-url", help="URL PE-Core đã cấu hình cho API và worker; xác minh revision và số token")
    args = parser.parse_args()
    env = Env(args.base, os.environ["LOCAL_STACK_DATABASE_URL"], args.storage, args.model_url)
    results = run(env, args.output)
    extensions = env.db.execute(
        "SELECT extname, extversion FROM pg_extension WHERE extname IN ('vector', 'postgis') ORDER BY 1"
    ).fetchall()
    report = {
        "baseCommit": git("rev-parse", "HEAD"),
        "uncommittedChanges": bool(git("status", "--porcelain")),
        "finishedAt": datetime.now(VN).isoformat(timespec="seconds"),
        "database": f"PostgreSQL {env.db.execute('SHOW server_version').fetchone()[0]}, "
        + ", ".join(" ".join(row) for row in extensions),
        "real": ["FastAPI qua HTTP", "PostgreSQL 001-008", "worker", "PaddleOCR"],
        "provinceCount": env.db.execute("SELECT count(*) FROM provinces").fetchone()[0],
        "substituted": {
            "Storage": "thư mục trên đĩa thay Supabase Storage",
            "LLM": "mẫu câu cố định thay OpenAI",
            "Encoder": "vector theo màu thay PE-Core-L14-336",
        },
        "cases": results,
    }
    if args.model_url:
        report["real"].append("PE-Core-L14-336")
        del report["substituted"]["Encoder"]
    args.output.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    (args.output / "results.json").write_text(text, encoding="utf-8", newline="\n")
    return 1 if any(row["result"] == "Failed" for row in results) else 0


if __name__ == "__main__":
    sys.exit(main())
