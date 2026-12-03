"""Explicit bootstrap of a private bucket; no project/account provisioning."""

import argparse
import sys
from urllib.parse import quote, urlparse

import httpx

from api.core.config import Settings


def ensure_private_bucket(settings: Settings, client: httpx.Client):
    url = settings.supabase_url
    key = settings.supabase_service_role_key
    if (
        not url
        or urlparse(url).scheme != "https"
        or not key
        or not settings.storage_bucket
        or "/" in settings.storage_bucket
    ):
        raise ValueError("Cần SUPABASE_URL HTTPS, khóa máy chủ và tên bucket hợp lệ.")
    credential = key.get_secret_value()
    headers = {"apikey": credential}
    if not credential.startswith("sb_secret_"):
        headers["Authorization"] = f"Bearer {credential}"
    base = url.rstrip("/") + "/storage/v1/bucket"
    result = client.get(base + "/" + quote(settings.storage_bucket, safe=""), headers=headers)
    if result.status_code == 404:
        result = client.post(
            base,
            headers=headers,
            json={"id": settings.storage_bucket, "name": settings.storage_bucket, "public": False},
        )
        result.raise_for_status()
        result = client.get(base + "/" + quote(settings.storage_bucket, safe=""), headers=headers)
    result.raise_for_status()
    bucket = result.json()
    if bucket.get("id") != settings.storage_bucket or bucket.get("public") is not False:
        raise ValueError(
            "Bucket hiện tại không khớp hoặc đang public; cần kiểm tra trước khi dùng."
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=["test", "live"])
    args = parser.parse_args()
    try:
        with httpx.Client(timeout=15, follow_redirects=False) as client:
            ensure_private_bucket(Settings(app_env=args.profile), client)
    except (ValueError, httpx.HTTPError):
        print(
            "Chưa xác nhận được bucket riêng tư. Kiểm tra cấu hình/Storage; không in khóa hoặc phản hồi chứa thông tin riêng.",
            file=sys.stderr,
        )
        return 1
    print("Đã xác nhận bucket riêng tư.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
