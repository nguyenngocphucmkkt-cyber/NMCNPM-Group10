"""Create synthetic demo accounts without overwriting an existing password."""

import argparse
import json
import sys
from uuid import UUID

import psycopg
from psycopg.rows import dict_row

from api.core.config import REPO_ROOT, Settings
from api.core.security import PASSWORDS


def seed_accounts(conn, settings: Settings):
    manifest = json.loads((REPO_ROOT / "demo/fixtures/accounts/accounts.json").read_text())
    if settings.demo_storage_limit_bytes is None:
        raise ValueError("Cần chốt DEMO_STORAGE_LIMIT_BYTES trước khi seed.")
    accounts = []
    for entry in manifest["accounts"]:
        secret = getattr(settings, entry["passwordEnv"].lower())
        password = secret.get_secret_value() if secret else ""
        if (
            len(password) < 8
            or not any(c.isupper() for c in password)
            or not any(c.islower() for c in password)
            or not any(c.isdigit() for c in password)
        ):
            raise ValueError("Mật khẩu demo phải có ít nhất 8 ký tự, chữ hoa, chữ thường và số.")
        accounts.append((entry, PASSWORDS.hash(password)))
    with conn.transaction():
        plan_id = UUID(manifest["planId"])
        conn.execute(
            "INSERT INTO storage_plans(plan_id, name, limit_bytes) VALUES (%s, 'Demo', %s) ON CONFLICT (plan_id) DO NOTHING",
            (plan_id, settings.demo_storage_limit_bytes),
        )
        plan = conn.execute(
            "SELECT limit_bytes FROM storage_plans WHERE plan_id = %s FOR UPDATE", (plan_id,)
        ).fetchone()
        if plan["limit_bytes"] != settings.demo_storage_limit_bytes:
            raise ValueError("Gói Demo đã có hạn mức khác; seed không tự thay hạn mức.")
        for account, encoded in accounts:
            user_id = UUID(account["userId"])
            conn.execute(
                """INSERT INTO users(user_id, email, display_name, plan_id) VALUES (%s, %s, %s, %s)
                         ON CONFLICT (user_id) DO NOTHING""",
                (user_id, account["email"], account["displayName"], plan_id),
            )
            row = conn.execute(
                "SELECT email FROM users WHERE user_id = %s FOR UPDATE", (user_id,)
            ).fetchone()
            if row["email"] != account["email"]:
                raise ValueError("UUID demo đã gắn với email khác.")
            conn.execute(
                "INSERT INTO login_credentials(user_id, password_hash) VALUES (%s, %s) ON CONFLICT (user_id) DO NOTHING",
                (user_id, encoded),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True, choices=["test", "live"])
    args = parser.parse_args()
    try:
        settings = Settings(app_env=args.profile)
        with psycopg.connect(
            **settings.connection_kwargs(), autocommit=True, row_factory=dict_row
        ) as conn:
            seed_accounts(conn, settings)
    except (ValueError, psycopg.Error):
        print(
            "Seed thất bại. Kiểm tra DB, quota và hai mật khẩu demo trong .env; không tự ghi đè tài khoản cũ.",
            file=sys.stderr,
        )
        return 1
    print(f"profile={args.profile}; hai tài khoản tổng hợp đã sẵn sàng; không in mật khẩu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
