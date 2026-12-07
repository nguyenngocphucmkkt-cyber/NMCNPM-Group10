-- CHỈ DÙNG TRONG TEST CÔ LẬP. Không phải migration sản phẩm.
-- Bản rút gọn các bảng mà 003 tham chiếu, chép cột/ràng buộc liên quan từ 001/002 của Cương
-- (origin/feature/auth-session, commit d5996c8). Khi db/migrations/001_*.sql và 002_*.sql có
-- trong working tree, fixture dùng file thật thay cho bản này.
CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA extensions;

CREATE TABLE storage_plans (
    plan_id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    limit_bytes BIGINT NOT NULL CHECK (limit_bytes > 0)
);

CREATE TABLE users (
    user_id UUID PRIMARY KEY,
    email VARCHAR(254) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    avatar_key VARCHAR(1024),
    plan_id UUID NOT NULL REFERENCES storage_plans(plan_id),
    used_bytes BIGINT NOT NULL DEFAULT 0 CHECK (used_bytes >= 0)
);

CREATE TABLE processing_requests (
    owner_id UUID NOT NULL REFERENCES users(user_id),
    request_id UUID NOT NULL,
    conversation_id UUID,
    proposal_id UUID,
    proposal_version INTEGER,
    request_type VARCHAR(50) NOT NULL,
    input JSONB NOT NULL CHECK (jsonb_typeof(input) = 'object'),
    input_hash VARCHAR(64) NOT NULL CHECK (input_hash ~ '^[0-9a-f]{64}$'),
    result_type VARCHAR CHECK (result_type IN ('search', 'album', 'message')),
    result_ref UUID,
    result JSONB NOT NULL DEFAULT '{"items": [], "error_code": null, "turn": null}',
    status VARCHAR NOT NULL CHECK (status IN ('RUNNING', 'SUCCEEDED', 'PARTIAL', 'FAILED')),
    event_version BIGINT NOT NULL DEFAULT 1 CHECK (event_version > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (owner_id, request_id)
);
