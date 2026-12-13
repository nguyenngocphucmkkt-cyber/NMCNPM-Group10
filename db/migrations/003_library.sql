-- 003 · Thư viện ảnh, tải lên và hàng đợi phân tích (chủ: Ngọc Phúc).
-- Căn cứ: Template2 §4.2.7, §4.2.8, §4.2.19, §4.2.20; T3 handoff §4.
-- Phụ thuộc 001 (users, storage_plans, extension vector/postgis trong schema extensions)
-- và 002 (processing_requests). Chiều vector 1024 theo .env.example (MODEL_EMBEDDING_DIM);
-- đã đối chiếu contracts/model.yaml tại nhánh Huy e625945: vector/model/revision, 1024 chiều.
-- Enum DB dùng mã tiếng Anh như 002: PENDING/RUNNING/SUCCEEDED/FAILED.

CREATE TABLE provinces (
    province_code VARCHAR(20) PRIMARY KEY,
    name VARCHAR(255) NOT NULL CHECK (length(btrim(name)) > 0),
    boundary geometry(MultiPolygon, 4326) NOT NULL CHECK (ST_IsValid(boundary))
);
CREATE INDEX provinces_boundary ON provinces USING GIST (boundary);

CREATE TABLE photos (
    photo_id UUID PRIMARY KEY,
    owner_id UUID NOT NULL REFERENCES users(user_id),
    lifecycle VARCHAR(16) NOT NULL DEFAULT 'ACTIVE' CHECK (lifecycle IN ('ACTIVE', 'DELETING')),
    deletion_request_id UUID,
    delete_progress JSONB,
    -- COLLATE "C": duy nhất theo từng byte, phân biệt hoa/thường và dấu như tên album của Quân.
    name VARCHAR(255) COLLATE "C" NOT NULL CHECK (length(btrim(name)) > 0 AND name = btrim(name)),
    storage_key VARCHAR(1024) NOT NULL UNIQUE,
    thumbnail_key VARCHAR(1024),
    format VARCHAR(10) NOT NULL CHECK (format IN ('png', 'jpg', 'jpeg')),
    size_bytes BIGINT NOT NULL CHECK (size_bytes > 0),
    width INTEGER NOT NULL CHECK (width > 0),
    height INTEGER NOT NULL CHECK (height > 0),
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    captured_at TIMESTAMPTZ,
    latitude DOUBLE PRECISION CHECK (latitude BETWEEN -90 AND 90),
    longitude DOUBLE PRECISION CHECK (longitude BETWEEN -180 AND 180),
    province_code VARCHAR(20) REFERENCES provinces(province_code),
    is_favorite BOOLEAN NOT NULL DEFAULT FALSE,
    ocr_text TEXT,
    ocr_normalized TEXT,
    embedding vector(1024),
    model_name VARCHAR(255),
    model_version VARCHAR(255),
    metadata_status VARCHAR(16) NOT NULL DEFAULT 'PENDING'
        CHECK (metadata_status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED')),
    ocr_status VARCHAR(16) NOT NULL DEFAULT 'PENDING'
        CHECK (ocr_status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED')),
    embedding_status VARCHAR(16) NOT NULL DEFAULT 'PENDING'
        CHECK (embedding_status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED')),
    UNIQUE (owner_id, name),
    UNIQUE (owner_id, photo_id),
    FOREIGN KEY (owner_id, deletion_request_id)
        REFERENCES processing_requests(owner_id, request_id) ON DELETE RESTRICT,
    CHECK ((latitude IS NULL) = (longitude IS NULL)),
    CHECK (province_code IS NULL OR latitude IS NOT NULL),
    CHECK (
        (lifecycle = 'ACTIVE' AND deletion_request_id IS NULL AND delete_progress IS NULL)
        OR (lifecycle = 'DELETING' AND deletion_request_id IS NOT NULL
            AND jsonb_typeof(delete_progress) = 'object')
    ),
    CHECK ((embedding IS NULL) = (model_name IS NULL) AND (model_name IS NULL) = (model_version IS NULL)),
    CHECK (embedding_status <> 'SUCCEEDED' OR embedding IS NOT NULL),
    CHECK (ocr_status <> 'SUCCEEDED' OR (ocr_text IS NOT NULL AND ocr_normalized IS NOT NULL))
);
-- Thư viện: ảnh ACTIVE của owner, mới nhất trước, phân trang ổn định theo (uploaded_at, photo_id).
CREATE INDEX photos_library ON photos (owner_id, uploaded_at DESC, photo_id DESC)
    WHERE lifecycle = 'ACTIVE';

CREATE TABLE upload_items (
    owner_id UUID NOT NULL REFERENCES users(user_id),
    item_id UUID NOT NULL,
    request_id UUID NOT NULL,
    expected_bytes BIGINT NOT NULL CHECK (expected_bytes > 0),
    stored_bytes BIGINT CHECK (stored_bytes > 0),
    reserved_bytes BIGINT NOT NULL DEFAULT 0 CHECK (reserved_bytes >= 0),
    photo_id_history UUID NOT NULL UNIQUE,
    photo_id UUID UNIQUE,
    stored_name VARCHAR(255) COLLATE "C" NOT NULL CHECK (length(btrim(stored_name)) > 0),
    -- Mỗi lượt PUT có attempt_id riêng và ghi Storage dưới <owner>/<photo>/<attempt_id>/...; lượt cũ
    -- bị tiếp quản không thể ghi đè byte của lượt mới. storage_key/thumbnail_key là key của lượt hiện tại.
    attempt_id UUID UNIQUE,
    storage_key VARCHAR(1024) UNIQUE,
    thumbnail_key VARCHAR(1024) UNIQUE,
    -- Bổ sung so với T2 §4.2.19: SHA-256 byte gốc đã lưu để nhận ra gửi lại cùng/khác nội dung.
    content_sha256 CHAR(64) CHECK (content_sha256 ~ '^[0-9a-f]{64}$'),
    status VARCHAR(16) NOT NULL
        CHECK (status IN ('RESERVED', 'UPLOADING', 'STORED', 'CLEANUP_PENDING', 'FAILED')),
    cleanup JSONB NOT NULL DEFAULT '{"original_deleted": false, "thumbnail_deleted": false}'
        CHECK (jsonb_typeof(cleanup) = 'object'
               AND jsonb_typeof(cleanup -> 'original_deleted') = 'boolean'
               AND jsonb_typeof(cleanup -> 'thumbnail_deleted') = 'boolean'),
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY (owner_id, item_id),
    FOREIGN KEY (owner_id, request_id)
        REFERENCES processing_requests(owner_id, request_id) ON DELETE RESTRICT,
    -- Ảnh bị xóa chỉ đặt photo_id = NULL, giữ owner_id và photo_id_history (PostgreSQL >= 15).
    FOREIGN KEY (owner_id, photo_id)
        REFERENCES photos(owner_id, photo_id) ON DELETE SET NULL (photo_id),
    CHECK (photo_id IS NULL OR photo_id = photo_id_history),
    CHECK ((attempt_id IS NULL) = (storage_key IS NULL)),
    CHECK (status NOT IN ('UPLOADING', 'CLEANUP_PENDING', 'STORED') OR attempt_id IS NOT NULL),
    CHECK (
        (status IN ('RESERVED', 'UPLOADING', 'CLEANUP_PENDING') AND reserved_bytes = expected_bytes)
        OR (status IN ('STORED', 'FAILED') AND reserved_bytes = 0)
    ),
    CHECK (status <> 'STORED' OR (stored_bytes = expected_bytes AND content_sha256 IS NOT NULL)),
    CHECK (updated_at >= created_at)
);
-- Tổng giữ chỗ của một tài khoản = SUM(reserved_bytes) các mục còn giữ.
CREATE INDEX upload_items_reserved ON upload_items (owner_id) WHERE reserved_bytes > 0;
CREATE INDEX upload_items_request ON upload_items (owner_id, request_id);

-- Việc dọn Storage bền vững cho từng lượt truyền (một dòng mỗi attempt_id).
-- ARMED: lượt đang truyền, đến hạn khi lượt đó bị coi là chết; PENDING: cần dọn ngay/thử lại;
-- RUNNING: một tiến trình đang dọn (có lease); DONE: đã dọn hoặc key đã thuộc ảnh STORED.
-- Mục CLEANUP_PENDING chỉ trả giữ chỗ khi việc dọn của đúng attempt hiện tại hoàn tất.
CREATE TABLE upload_cleanup_tasks (
    attempt_id UUID PRIMARY KEY,
    owner_id UUID NOT NULL,
    item_id UUID NOT NULL,
    object_keys TEXT[] NOT NULL CHECK (cardinality(object_keys) > 0),
    status VARCHAR(16) NOT NULL CHECK (status IN ('ARMED', 'PENDING', 'RUNNING', 'DONE')),
    attempt_count INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count >= 0),
    next_attempt_at TIMESTAMPTZ,
    lease_token UUID,
    lease_until TIMESTAMPTZ,
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    FOREIGN KEY (owner_id, item_id) REFERENCES upload_items(owner_id, item_id) ON DELETE CASCADE,
    CHECK ((status = 'RUNNING') = (lease_token IS NOT NULL AND lease_until IS NOT NULL)),
    CHECK ((status IN ('ARMED', 'PENDING')) = (next_attempt_at IS NOT NULL)),
    CHECK (updated_at >= created_at)
);
CREATE INDEX upload_cleanup_due ON upload_cleanup_tasks (next_attempt_at) WHERE status IN ('ARMED', 'PENDING');
CREATE INDEX upload_cleanup_lease ON upload_cleanup_tasks (lease_until) WHERE status = 'RUNNING';
CREATE INDEX upload_cleanup_item ON upload_cleanup_tasks (owner_id, item_id);

CREATE TABLE image_jobs (
    job_id UUID PRIMARY KEY,
    photo_id UUID NOT NULL REFERENCES photos(photo_id) ON DELETE CASCADE,
    job_type VARCHAR(16) NOT NULL CHECK (job_type IN ('METADATA', 'OCR', 'EMBEDDING')),
    status VARCHAR(16) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED')),
    attempt_count INTEGER NOT NULL DEFAULT 0 CHECK (attempt_count BETWEEN 0 AND 3),
    lease_token UUID,
    lease_until TIMESTAMPTZ,
    heartbeat_at TIMESTAMPTZ,
    next_attempt_at TIMESTAMPTZ,
    retryable BOOLEAN NOT NULL DEFAULT FALSE,
    error_code VARCHAR(64),
    last_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CHECK (
        (status = 'RUNNING' AND lease_token IS NOT NULL AND heartbeat_at IS NOT NULL
         AND lease_until IS NOT NULL AND lease_until > heartbeat_at)
        OR (status <> 'RUNNING' AND lease_token IS NULL AND lease_until IS NULL)
    ),
    CHECK ((status = 'PENDING') = (next_attempt_at IS NOT NULL)),
    CHECK (updated_at >= created_at)
);
-- Một job còn hoạt động cho mỗi ảnh và bước.
CREATE UNIQUE INDEX image_jobs_active ON image_jobs (photo_id, job_type)
    WHERE status IN ('PENDING', 'RUNNING');
CREATE INDEX image_jobs_due ON image_jobs (next_attempt_at) WHERE status = 'PENDING';
CREATE INDEX image_jobs_lease ON image_jobs (lease_until) WHERE status = 'RUNNING';

-- Backend là điểm truy cập dữ liệu duy nhất, giống 001/002.
ALTER TABLE provinces ENABLE ROW LEVEL SECURITY;
ALTER TABLE photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE upload_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE upload_cleanup_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE image_jobs ENABLE ROW LEVEL SECURITY;

-- Port SQL nội bộ cho Search của Huy: một dòng mỗi ảnh, không đưa key Storage ra projection.
-- Giữ cả lifecycle/status để Search lọc ảnh sẵn sàng và kiểm lại ảnh trong lịch sử.
-- OFFSET 0 giữ nguyên số dòng nhưng làm view không tự động updatable (PostgreSQL CREATE VIEW).
CREATE VIEW library_search_photos WITH (security_invoker = true) AS
SELECT photo_id, owner_id, lifecycle, metadata_status, ocr_status, embedding_status,
       uploaded_at, captured_at, province_code, latitude, longitude, ocr_normalized,
       embedding, model_name, model_version
FROM photos
OFFSET 0;

REVOKE ALL ON library_search_photos FROM PUBLIC;
-- Supabase có thể cấp quyền mặc định cho các role Data API. Không công khai port nội bộ.
DO $library_search_permissions$
DECLARE
    role_name TEXT;
BEGIN
    FOR role_name IN SELECT rolname FROM pg_roles WHERE rolname IN ('anon', 'authenticated', 'service_role')
    LOOP
        EXECUTE format('REVOKE ALL ON TABLE %I.library_search_photos FROM %I', current_schema(), role_name);
        IF role_name = 'service_role' THEN
            EXECUTE format('GRANT SELECT ON TABLE %I.library_search_photos TO %I', current_schema(), role_name);
        END IF;
    END LOOP;
END;
$library_search_permissions$;
