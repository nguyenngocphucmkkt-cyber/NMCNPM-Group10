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
    email VARCHAR(254) NOT NULL UNIQUE CHECK (email = lower(btrim(email))),
    display_name VARCHAR(100) NOT NULL CHECK (length(btrim(display_name)) > 0),
    avatar_key VARCHAR(1024),
    plan_id UUID NOT NULL REFERENCES storage_plans(plan_id),
    used_bytes BIGINT NOT NULL DEFAULT 0 CHECK (used_bytes >= 0)
);

CREATE TABLE login_credentials (
    user_id UUID PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
    password_hash VARCHAR(255),
    google_sub VARCHAR(255) UNIQUE,
    CHECK (password_hash IS NOT NULL OR google_sub IS NOT NULL)
);

CREATE TABLE email_verifications (
    verification_id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    email VARCHAR(254) NOT NULL,
    purpose VARCHAR NOT NULL CHECK (purpose IN ('REGISTER', 'RESET_PASSWORD', 'SET_PASSWORD', 'LINK_GOOGLE')),
    request_id UUID NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}' CHECK (jsonb_typeof(payload) = 'object'),
    code_hash VARCHAR(255),
    failed_attempts INTEGER NOT NULL DEFAULT 0 CHECK (failed_attempts BETWEEN 0 AND 5),
    last_sent_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ NOT NULL,
    is_invalidated BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (email, purpose, request_id),
    CHECK (expires_at > created_at),
    CHECK ((purpose = 'REGISTER' AND user_id IS NULL) OR (purpose <> 'REGISTER' AND user_id IS NOT NULL)),
    CHECK (code_hash IS NULL OR last_sent_at IS NOT NULL),
    CHECK (is_invalidated OR purpose = 'LINK_GOOGLE' OR code_hash IS NOT NULL),
    CHECK (failed_attempts < 5 OR is_invalidated),
    CHECK (NOT is_invalidated OR (payload = '{}'::jsonb AND code_hash IS NULL))
);
CREATE UNIQUE INDEX email_verifications_active ON email_verifications(email, purpose)
    WHERE NOT is_invalidated;

CREATE TABLE sessions (
    session_id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    access_token_hash VARCHAR(255) NOT NULL UNIQUE,
    access_expires_at TIMESTAMPTZ NOT NULL,
    refresh_expires_at TIMESTAMPTZ NOT NULL,
    is_revoked BOOLEAN NOT NULL DEFAULT FALSE,
    revoked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CHECK (access_expires_at > created_at AND access_expires_at <= refresh_expires_at),
    CHECK (refresh_expires_at > created_at AND refresh_expires_at <= created_at + INTERVAL '7 days'),
    CHECK (is_revoked = (revoked_at IS NOT NULL))
);
CREATE INDEX sessions_owner ON sessions(user_id);

CREATE TABLE session_refresh_tokens (
    refresh_token_id UUID PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMPTZ NOT NULL,
    used_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    CHECK (expires_at > created_at),
    CHECK (used_at IS NULL OR (used_at >= created_at AND used_at <= expires_at))
);
CREATE UNIQUE INDEX session_refresh_tokens_current ON session_refresh_tokens(session_id)
    WHERE used_at IS NULL;

-- Backend is the only data entry point. No Supabase anonymous/authenticated table access.
ALTER TABLE storage_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE login_credentials ENABLE ROW LEVEL SECURITY;
ALTER TABLE email_verifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE session_refresh_tokens ENABLE ROW LEVEL SECURITY;
