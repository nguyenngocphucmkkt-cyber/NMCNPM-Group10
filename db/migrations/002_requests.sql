-- Conversation/proposal tables arrive in 006; cross-domain FKs belong to 007.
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
    PRIMARY KEY (owner_id, request_id),
    CHECK ((proposal_id IS NULL AND proposal_version IS NULL) OR
           (proposal_id IS NOT NULL AND proposal_version IS NOT NULL AND proposal_version > 0)),
    CHECK ((result_ref IS NULL) = (result_type IS NULL)),
    CHECK (jsonb_typeof(result) = 'object' AND result ? 'items' AND jsonb_typeof(result -> 'items') = 'array'),
    CHECK (updated_at >= created_at)
);
CREATE UNIQUE INDEX processing_requests_proposal ON processing_requests(owner_id, proposal_id, proposal_version)
    WHERE proposal_id IS NOT NULL;
CREATE INDEX processing_requests_conversation ON processing_requests(conversation_id)
    WHERE conversation_id IS NOT NULL;
ALTER TABLE processing_requests ENABLE ROW LEVEL SECURITY;

-- A new client ID for the same proposal/version remains reserved for that request.
CREATE TABLE processing_request_aliases (
    owner_id UUID NOT NULL,
    alias_request_id UUID NOT NULL,
    canonical_request_id UUID NOT NULL,
    PRIMARY KEY (owner_id, alias_request_id),
    FOREIGN KEY (owner_id, canonical_request_id)
        REFERENCES processing_requests(owner_id, request_id) ON DELETE RESTRICT,
    CHECK (alias_request_id <> canonical_request_id)
);
ALTER TABLE processing_request_aliases ENABLE ROW LEVEL SECURITY;
