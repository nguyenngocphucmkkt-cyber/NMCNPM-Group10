"""Interactive two-owner smoke. Uses a new upload and an explicitly confirmed demo album."""

import argparse
import getpass
import time
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit
import httpx


class SmokeError(RuntimeError):
    pass


def check(ok, message):
    if not ok:
        raise SmokeError(message)


def call(client, method, route, token=None, *, expected=(200, 201, 202, 204), **kwargs):
    headers = dict(kwargs.pop("headers", {}))
    if token:
        headers["Authorization"] = "Bearer " + token
    response = client.request(method, route, headers=headers, **kwargs)
    check(response.status_code in expected, f"{method} {route}: HTTP {response.status_code}")
    return response.json() if response.content and response.status_code < 400 else {}


def wait_ready(read, done, failed, label, seconds=180):
    deadline = time.monotonic() + seconds
    while True:
        row = read()
        if failed(row):
            raise SmokeError(label + " đã báo lỗi.")
        if done(row):
            return row
        if time.monotonic() >= deadline:
            raise SmokeError(label + " quá thời gian chờ.")
        time.sleep(1)


def run(client, creds, image, term):
    sessions = []
    try:
        for email, password in creds:
            result = call(
                client,
                "POST",
                "auth/login",
                json={"email": email, "password": password},
            )
            sessions.append(result["accessToken"])
        a, b = sessions
        owner_a = call(client, "GET", "me", a)["userId"]
        owner_b = call(client, "GET", "me", b)["userId"]
        check(owner_a != owner_b, "Cần hai tài khoản khác nhau.")
        print("Đã kiểm tra hai phiên độc lập.")
        data = image.read_bytes()
        rid, item = str(uuid4()), str(uuid4())
        call(
            client,
            "POST",
            "uploads",
            a,
            json=dict(requestId=rid, items=[dict(itemId=item, name=image.name, sizeBytes=len(data))]),
        )
        media = "image/png" if data.startswith(b"\x89PNG") else "image/jpeg"
        stored = call(
            client, "PUT", f"uploads/{rid}/items/{item}", a, content=data, headers={"Content-Type": media}
        )
        photo = stored["photo"]["photoId"]
        wait_ready(
            lambda: call(client, "GET", "requests/" + rid, a),
            lambda x: x["status"] == "SUCCEEDED",
            lambda x: x["status"] in ("FAILED", "PARTIAL"),
            "Upload",
        )
        steps = ("metadataStatus", "ocrStatus", "embeddingStatus")
        wait_ready(
            lambda: call(client, "GET", "photos/" + photo, a),
            lambda x: all(x[k] == "SUCCEEDED" for k in steps),
            lambda x: any(x[k] == "FAILED" for k in steps),
            "Worker",
        )
        query = call(
            client, "POST", "searches", a, json=dict(requestId=str(uuid4()), criteria=dict(ocrKeyword=term))
        )
        found = {r["photoId"] for r in query["items"] if r["available"]}
        nxt = query["nextOffset"]
        while nxt is not None:
            row = call(client, "GET", "searches/" + query["searchId"], a, params={"offset": nxt})
            found.update(r["photoId"] for r in row["items"] if r["available"])
            check(row["nextOffset"] is None or row["nextOffset"] > nxt, "Offset không tăng.")
            nxt = row["nextOffset"]
        check(photo in found, "Ảnh vừa tải chưa có trong kết quả OCR.")
        print("Ảnh tải mới đã qua ba bước của worker và xuất hiện trong kết quả.")
        conversation = call(client, "POST", "conversations", a, json={"requestId": str(uuid4())})[
            "conversationId"
        ]
        turn = call(
            client,
            "POST",
            f"conversations/{conversation}/messages",
            a,
            json={
                "requestId": str(uuid4()),
                "text": "Tạo album Demo " + rid[:8] + " từ các ảnh có chữ " + term,
            },
        )
        proposal = turn["proposal"]
        check(proposal is not None, "Trợ lý chưa lập đề xuất: " + turn["reply"]["content"])
        proposal_id, version = proposal["proposalId"], proposal["version"]
        confirm = dict(requestId=str(uuid4()), version=version)
        route = f"proposals/{proposal_id}/confirm"
        # Discard the first response deliberately; recover by request ID before replay.
        call(client, "POST", route, a, json=confirm)
        status = wait_ready(
            lambda: call(client, "GET", "requests/" + confirm["requestId"], a),
            lambda x: x["status"] == "SUCCEEDED",
            lambda x: x["status"] in ("PARTIAL", "FAILED"),
            "Tạo album",
        )
        album = status["resultRef"]
        call(client, "POST", route, a, json=confirm)
        check(
            call(client, "GET", "requests/" + confirm["requestId"], a)["resultRef"] == album,
            "Lặp xác nhận đã đổi album.",
        )
        album_data = call(client, "GET", "albums/" + album, a)
        members = album_data["photoIds"]
        check(photo in members and len(members) == len(set(members)), "Sai danh sách ảnh của album.")
        for route in (
            "photos/" + photo,
            "photos/" + photo + "/url",
            "albums/" + album,
            "searches/" + query["searchId"],
            "conversations/" + conversation,
            "requests/" + confirm["requestId"],
        ):
            call(client, "GET", route, b, expected=(404,))
        print("Xác nhận lại cùng album. Tài khoản B bị từ chối ở sáu tài nguyên của A.")
    finally:
        for token in sessions:
            call(client, "POST", "auth/logout", token)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=["test", "live"], required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--ocr", required=True)
    args = parser.parse_args()
    url = urlsplit(args.base)
    loopback = url.hostname in ("localhost", "127.0.0.1", "::1")
    check(
        (url.scheme == "https" or (loopback and url.scheme == "http"))
        and not url.username
        and not url.password
        and not url.query
        and not url.fragment
        and url.path.rstrip("/") == "/v1",
        "Cần base URL /v1 tin cậy.",
    )
    check(args.profile != "test" or loopback, "Profile test cần API loopback.")
    check(
        args.image.is_file()
        and args.image.suffix.lower() in (".jpg", ".jpeg", ".png")
        and args.ocr.strip(),
        "Cần JPEG/PNG và chữ thật có trong ảnh.",
    )
    creds = [(input("Email tài khoản thử " + x + ": "), getpass.getpass("Mật khẩu: ")) for x in ("A", "B")]
    with httpx.Client(base_url=args.base.rstrip("/") + "/", timeout=45, follow_redirects=False) as client:
        run(client, creds, args.image, args.ocr)


if __name__ == "__main__":
    main()
