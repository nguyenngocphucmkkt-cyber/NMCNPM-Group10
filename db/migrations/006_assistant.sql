-- Template2 4.2.13-17. Requires 004; run in the shared migration transaction.
-- English enum codes map to the business labels in T2 and the v1 wire contract.
-- This migration never creates users/photos/processing_requests or their FKs.

CREATE TABLE conversations (
    conversation_id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    title varchar(255),
    state jsonb NOT NULL DEFAULT '{}'::jsonb,
    state_version bigint NOT NULL DEFAULT 0 CHECK (state_version >= 0),
    latest_reply_id uuid,
    deleted_at timestamptz,
    created_at timestamptz NOT NULL,
    updated_at timestamptz NOT NULL,
    CONSTRAINT conversations_state_object CHECK (jsonb_typeof(state) = 'object'),
    CONSTRAINT conversations_time_order CHECK (
        updated_at >= created_at AND (deleted_at IS NULL OR deleted_at >= created_at)
    )
);

CREATE INDEX conversations_owner_updated_idx
    ON conversations (owner_id, updated_at DESC, conversation_id)
    WHERE deleted_at IS NULL;

CREATE TABLE action_proposals (
    proposal_id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    conversation_id uuid REFERENCES conversations(conversation_id) ON DELETE SET NULL,
    version integer NOT NULL DEFAULT 1 CHECK (version > 0),
    action_type varchar NOT NULL CHECK (action_type IN (
        'CREATE_ALBUM', 'CREATE_EMPTY_ALBUM', 'RENAME_PHOTO', 'RENAME_ALBUM',
        'ADD_PHOTOS', 'REMOVE_PHOTOS', 'DELETE_PHOTO', 'DELETE_ALBUM'
    )),
    payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    status varchar NOT NULL CHECK (status IN (
        'PENDING', 'CANCELLED', 'EXPIRED', 'RUNNING', 'SUCCEEDED', 'PARTIAL', 'FAILED'
    )),
    expires_at timestamptz NOT NULL,
    created_at timestamptz NOT NULL,
    updated_at timestamptz NOT NULL,
    CONSTRAINT action_proposals_owner_id_unique UNIQUE (owner_id, proposal_id),
    CONSTRAINT action_proposals_payload_object CHECK (jsonb_typeof(payload) = 'object'),
    CONSTRAINT action_proposals_time_order CHECK (
        expires_at > created_at AND updated_at >= created_at
    )
);

CREATE UNIQUE INDEX action_proposals_one_pending_idx ON action_proposals (conversation_id)
    WHERE status = 'PENDING' AND conversation_id IS NOT NULL;
CREATE INDEX action_proposals_owner_created_idx
    ON action_proposals (owner_id, created_at DESC, proposal_id);
CREATE INDEX action_proposals_conversation_idx ON action_proposals (conversation_id);

CREATE TABLE messages (
    message_id uuid PRIMARY KEY,
    conversation_id uuid NOT NULL REFERENCES conversations(conversation_id) ON DELETE CASCADE,
    sequence_no integer NOT NULL CHECK (sequence_no > 0),
    request_id uuid NOT NULL,
    role varchar NOT NULL CHECK (role IN ('user', 'assistant')),
    kind varchar NOT NULL CHECK (kind IN (
        'TEXT', 'CLARIFICATION', 'SEARCH_RESULT', 'PROPOSAL', 'EXECUTION_RESULT', 'ERROR'
    )),
    content text NOT NULL,
    proposal_id uuid REFERENCES action_proposals(proposal_id) ON DELETE RESTRICT,
    proposal_version integer,
    proposal_snapshot jsonb,
    created_at timestamptz NOT NULL,
    CONSTRAINT messages_sequence_unique UNIQUE (conversation_id, sequence_no),
    CONSTRAINT messages_request_role_unique UNIQUE (conversation_id, request_id, role),
    CONSTRAINT messages_proposal_complete CHECK (
        (proposal_id IS NULL AND proposal_version IS NULL AND proposal_snapshot IS NULL)
        OR (proposal_id IS NOT NULL AND proposal_version IS NOT NULL
            AND proposal_version > 0 AND proposal_snapshot IS NOT NULL
            AND jsonb_typeof(proposal_snapshot) = 'object')
    ),
    CONSTRAINT messages_proposal_kind CHECK (kind <> 'PROPOSAL' OR proposal_id IS NOT NULL)
);

CREATE INDEX messages_proposal_idx ON messages (proposal_id);

ALTER TABLE conversations ADD CONSTRAINT conversations_latest_reply_fk
    FOREIGN KEY (latest_reply_id) REFERENCES messages(message_id) ON DELETE SET NULL
    DEFERRABLE INITIALLY DEFERRED;

CREATE TABLE conversation_results (
    conversation_id uuid NOT NULL REFERENCES conversations(conversation_id) ON DELETE CASCADE,
    position integer NOT NULL CHECK (position > 0),
    message_id uuid NOT NULL REFERENCES messages(message_id) ON DELETE CASCADE,
    photo_id uuid,
    photo_id_history uuid NOT NULL,
    PRIMARY KEY (conversation_id, position),
    CONSTRAINT conversation_results_photo_history CHECK (
        photo_id IS NULL OR photo_id = photo_id_history
    )
);

CREATE INDEX conversation_results_message_idx ON conversation_results (message_id);
CREATE INDEX conversation_results_photo_idx ON conversation_results (photo_id);

CREATE TABLE proposal_items (
    proposal_id uuid NOT NULL REFERENCES action_proposals(proposal_id) ON DELETE CASCADE,
    proposal_version integer NOT NULL CHECK (proposal_version > 0),
    position integer NOT NULL CHECK (position > 0),
    target_type varchar NOT NULL CHECK (target_type IN ('photo', 'album')),
    target_id_history uuid NOT NULL,
    PRIMARY KEY (proposal_id, proposal_version, position),
    CONSTRAINT proposal_items_target_unique UNIQUE (
        proposal_id, proposal_version, target_type, target_id_history
    )
);

-- These checks concern only tables owned by Album/Assistant. They are deferred
-- so a turn/proposal can be assembled atomically in any order within one UoW.
CREATE FUNCTION assistant_validate_conversation_links() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    affected_id uuid;
    current_conversation conversations%ROWTYPE;
BEGIN
    affected_id := NEW.conversation_id;
    SELECT * INTO current_conversation FROM conversations WHERE conversation_id = affected_id;
    IF NOT FOUND THEN RETURN NULL; END IF;
    IF current_conversation.latest_reply_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM messages WHERE message_id = current_conversation.latest_reply_id
            AND conversation_id = affected_id AND role = 'assistant'
    ) THEN
        RAISE EXCEPTION 'Latest reply must be an assistant message in this conversation'
            USING ERRCODE = '23514';
    END IF;
    IF EXISTS (
        SELECT 1 FROM conversation_results r
        JOIN messages m ON m.message_id = r.message_id
        WHERE r.conversation_id = affected_id
            AND (m.conversation_id <> affected_id OR m.role <> 'assistant'
                OR r.message_id IS DISTINCT FROM current_conversation.latest_reply_id)
    ) THEN
        RAISE EXCEPTION 'Conversation results must belong to its latest reply'
            USING ERRCODE = '23514';
    END IF;
    IF EXISTS (
        SELECT 1 FROM action_proposals p WHERE p.conversation_id = affected_id
            AND p.owner_id <> current_conversation.owner_id
    ) OR EXISTS (
        SELECT 1 FROM messages m JOIN action_proposals p USING (proposal_id)
        WHERE m.conversation_id = affected_id AND (
            p.owner_id <> current_conversation.owner_id
            OR p.conversation_id IS DISTINCT FROM affected_id
        )
    ) THEN
        RAISE EXCEPTION 'Proposal must have the same owner and conversation'
            USING ERRCODE = '23514';
    END IF;
    RETURN NULL;
END;
$$;

CREATE CONSTRAINT TRIGGER conversations_links_check
AFTER INSERT OR UPDATE ON conversations DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION assistant_validate_conversation_links();
CREATE CONSTRAINT TRIGGER messages_links_check
AFTER INSERT OR UPDATE ON messages DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION assistant_validate_conversation_links();
CREATE CONSTRAINT TRIGGER conversation_results_links_check
AFTER INSERT OR UPDATE ON conversation_results DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION assistant_validate_conversation_links();
CREATE CONSTRAINT TRIGGER action_proposals_links_check
AFTER INSERT OR UPDATE ON action_proposals DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION assistant_validate_conversation_links();

CREATE FUNCTION assistant_preserve_history() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_TABLE_NAME = 'conversations' THEN
        IF OLD.deleted_at IS NOT NULL AND NEW.deleted_at IS DISTINCT FROM OLD.deleted_at THEN
            RAISE EXCEPTION 'Conversation deletion marker is immutable' USING ERRCODE = '23514';
        END IF;
        IF NEW.state_version < OLD.state_version OR (
            (NEW.state IS DISTINCT FROM OLD.state
                OR NEW.latest_reply_id IS DISTINCT FROM OLD.latest_reply_id
                OR NEW.deleted_at IS DISTINCT FROM OLD.deleted_at)
            AND NEW.state_version <= OLD.state_version
        ) THEN
            RAISE EXCEPTION 'Conversation state changes must advance state_version'
                USING ERRCODE = '23514';
        END IF;
    ELSIF TG_TABLE_NAME = 'messages' THEN
        IF ROW(NEW.proposal_id, NEW.proposal_version, NEW.proposal_snapshot)
            IS DISTINCT FROM ROW(OLD.proposal_id, OLD.proposal_version, OLD.proposal_snapshot) THEN
            RAISE EXCEPTION 'Presented proposal snapshot is immutable' USING ERRCODE = '23514';
        END IF;
    ELSIF TG_TABLE_NAME = 'conversation_results' THEN
        IF NEW.photo_id_history IS DISTINCT FROM OLD.photo_id_history THEN
            RAISE EXCEPTION 'Historical photo ID is immutable' USING ERRCODE = '23514';
        END IF;
    ELSIF TG_TABLE_NAME = 'proposal_items' THEN
        -- The parent is already gone during ON DELETE CASCADE; allow cleanup.
        IF EXISTS (SELECT 1 FROM action_proposals WHERE proposal_id = OLD.proposal_id) THEN
            RAISE EXCEPTION 'Proposal version items are immutable; insert a new version'
                USING ERRCODE = '23514';
        END IF;
    END IF;
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER conversations_preserve_history BEFORE UPDATE ON conversations
FOR EACH ROW EXECUTE FUNCTION assistant_preserve_history();
CREATE TRIGGER messages_preserve_history BEFORE UPDATE ON messages
FOR EACH ROW EXECUTE FUNCTION assistant_preserve_history();
CREATE TRIGGER conversation_results_preserve_history BEFORE UPDATE ON conversation_results
FOR EACH ROW EXECUTE FUNCTION assistant_preserve_history();
CREATE TRIGGER proposal_items_preserve_history BEFORE UPDATE OR DELETE ON proposal_items
FOR EACH ROW EXECUTE FUNCTION assistant_preserve_history();

CREATE FUNCTION assistant_valid_state(value jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE
    field_name text;
    item jsonb;
    criteria jsonb;
BEGIN
    IF jsonb_typeof(value) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
    IF value ? 'current_task' AND NOT COALESCE(value->>'current_task' IN (
        'NONE', 'SEARCH', 'CREATE_ALBUM', 'CREATE_EMPTY_ALBUM', 'RENAME',
        'ADD_PHOTOS', 'REMOVE_PHOTOS', 'DELETE', 'INFO'
    ), false) THEN RETURN false; END IF;
    IF value ? 'clarification_count' AND (
        jsonb_typeof(value->'clarification_count') IS DISTINCT FROM 'number'
        OR value->>'clarification_count' !~ '^[0-2]$'
    ) THEN RETURN false; END IF;
    FOREACH field_name IN ARRAY ARRAY['selected_album_id', 'pending_proposal_id'] LOOP
        IF value ? field_name AND value->field_name <> 'null'::jsonb THEN
            IF jsonb_typeof(value->field_name) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
            PERFORM (value->>field_name)::uuid;
        END IF;
    END LOOP;
    FOREACH field_name IN ARRAY ARRAY['selected_photo_ids', 'focus_photo_ids', 'missing_info'] LOOP
        IF NOT value ? field_name THEN CONTINUE; END IF;
        IF jsonb_typeof(value->field_name) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
        IF (SELECT count(*) <> count(DISTINCT element)
            FROM jsonb_array_elements(value->field_name) AS entries(element)) THEN RETURN false; END IF;
        FOR item IN SELECT * FROM jsonb_array_elements(value->field_name) LOOP
            IF jsonb_typeof(item) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
            IF field_name = 'missing_info' THEN
                IF item #>> '{}' NOT IN ('DESCRIPTION', 'NEW_NAME', 'PHOTOS', 'ALBUM', 'TIME', 'LOCATION')
                    THEN RETURN false; END IF;
            ELSE
                PERFORM (item #>> '{}')::uuid;
            END IF;
        END LOOP;
    END LOOP;
    criteria := value->'criteria';
    IF criteria IS NOT NULL AND criteria <> 'null'::jsonb THEN
        IF jsonb_typeof(criteria) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
        FOREACH field_name IN ARRAY ARRAY['content_text', 'ocr_keyword', 'province_code', 'date_from', 'date_to'] LOOP
            IF criteria ? field_name AND criteria->field_name <> 'null'::jsonb
                AND jsonb_typeof(criteria->field_name) IS DISTINCT FROM 'string'
                THEN RETURN false; END IF;
        END LOOP;
        IF criteria ? 'time_type' AND NOT COALESCE(criteria->>'time_type' IN ('CAPTURED', 'UPLOADED'), false)
            THEN RETURN false; END IF;
        FOREACH field_name IN ARRAY ARRAY['date_from', 'date_to'] LOOP
            IF criteria->>field_name IS NOT NULL THEN
                IF criteria->>field_name !~ '^\d{4}-\d{2}-\d{2}$' THEN RETURN false; END IF;
                PERFORM (criteria->>field_name)::date;
            END IF;
        END LOOP;
        IF (criteria->>'date_from')::date > (criteria->>'date_to')::date THEN RETURN false; END IF;
    END IF;
    RETURN true;
EXCEPTION WHEN invalid_text_representation OR datetime_field_overflow OR invalid_datetime_format THEN
    RETURN false;
END;
$$;

ALTER TABLE conversations ADD CONSTRAINT conversations_state_shape
    CHECK (assistant_valid_state(state));

CREATE FUNCTION assistant_valid_payload(kind text, value jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE
    target jsonb;
BEGIN
    IF jsonb_typeof(value) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
    IF kind IN ('CREATE_ALBUM', 'CREATE_EMPTY_ALBUM') THEN
        RETURN jsonb_typeof(value->'album_name') = 'string'
            AND albums_valid_name(value->>'album_name')
            AND (kind <> 'CREATE_ALBUM' OR NOT value ? 'based_on_partial_search'
                OR jsonb_typeof(value->'based_on_partial_search') = 'boolean');
    ELSIF kind IN ('RENAME_PHOTO', 'RENAME_ALBUM') THEN
        RETURN jsonb_typeof(value->'old_name') = 'string'
            AND char_length(value->>'old_name') <= 255
            AND jsonb_typeof(value->'new_name') = 'string'
            AND albums_valid_name(value->>'new_name');
    ELSIF kind IN ('ADD_PHOTOS', 'REMOVE_PHOTOS') THEN
        IF jsonb_typeof(value->'album_id') IS DISTINCT FROM 'string' THEN RETURN false; END IF;
        PERFORM (value->>'album_id')::uuid;
        RETURN true;
    ELSE
        IF jsonb_typeof(value->'impact_snapshot') IS DISTINCT FROM 'object'
            OR jsonb_typeof(value->'impact_snapshot'->'targets') IS DISTINCT FROM 'array'
            THEN RETURN false; END IF;
        IF value->'impact_snapshot'->>'effect' IS DISTINCT FROM (CASE WHEN kind = 'DELETE_PHOTO'
            THEN 'DELETE_ORIGINAL_AND_LINKS' ELSE 'DELETE_ALBUM_KEEP_ORIGINALS' END)
            THEN RETURN false; END IF;
        FOR target IN SELECT * FROM jsonb_array_elements(value->'impact_snapshot'->'targets') LOOP
            IF jsonb_typeof(target) IS DISTINCT FROM 'object'
                OR jsonb_typeof(target->'target_id_history') IS DISTINCT FROM 'string'
                OR jsonb_typeof(target->'name') IS DISTINCT FROM 'string'
                OR char_length(target->>'name') > 255 THEN RETURN false; END IF;
            PERFORM (target->>'target_id_history')::uuid;
            IF kind = 'DELETE_PHOTO' THEN
                IF target->>'target_type' IS DISTINCT FROM 'photo'
                    OR jsonb_typeof(target->'album_count') IS DISTINCT FROM 'number'
                    OR target->>'album_count' !~ '^\d+$'
                    OR target ? 'photo_count' THEN RETURN false; END IF;
            ELSE
                IF target->>'target_type' IS DISTINCT FROM 'album'
                    OR jsonb_typeof(target->'photo_count') IS DISTINCT FROM 'number'
                    OR target->>'photo_count' !~ '^\d+$'
                    OR target ? 'album_count' THEN RETURN false; END IF;
            END IF;
            IF NOT target ? 'preview_photo_id_history' THEN RETURN false; END IF;
            IF target->'preview_photo_id_history' <> 'null'::jsonb THEN
                IF jsonb_typeof(target->'preview_photo_id_history') IS DISTINCT FROM 'string'
                    THEN RETURN false; END IF;
                PERFORM (target->>'preview_photo_id_history')::uuid;
                IF kind = 'DELETE_PHOTO' AND target->>'preview_photo_id_history'
                    IS DISTINCT FROM target->>'target_id_history' THEN RETURN false; END IF;
            END IF;
        END LOOP;
        RETURN true;
    END IF;
EXCEPTION WHEN invalid_text_representation THEN RETURN false;
END;
$$;

ALTER TABLE action_proposals ADD CONSTRAINT action_proposals_payload_shape
    CHECK (COALESCE(assistant_valid_payload(action_type, payload), false));

CREATE FUNCTION assistant_validate_proposal_items() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    proposal action_proposals%ROWTYPE;
    item_count bigint;
    wrong_type boolean;
BEGIN
    SELECT * INTO proposal FROM action_proposals WHERE proposal_id = NEW.proposal_id;
    IF NOT FOUND THEN RETURN NULL; END IF;
    SELECT count(*), COALESCE(bool_or(target_type <> CASE
        WHEN proposal.action_type IN ('RENAME_ALBUM', 'DELETE_ALBUM') THEN 'album' ELSE 'photo' END), false)
        INTO item_count, wrong_type FROM proposal_items
        WHERE proposal_id = proposal.proposal_id AND proposal_version = proposal.version;
    IF wrong_type
        OR (proposal.action_type = 'CREATE_ALBUM' AND item_count NOT BETWEEN 1 AND 100)
        OR (proposal.action_type = 'CREATE_EMPTY_ALBUM' AND item_count <> 0)
        OR (proposal.action_type IN ('RENAME_PHOTO', 'RENAME_ALBUM') AND item_count <> 1)
        OR (proposal.action_type IN ('ADD_PHOTOS', 'REMOVE_PHOTOS', 'DELETE_PHOTO', 'DELETE_ALBUM') AND item_count = 0)
        OR EXISTS (SELECT 1 FROM proposal_items WHERE proposal_id = proposal.proposal_id
            AND proposal_version > proposal.version)
    THEN
        RAISE EXCEPTION 'Proposal item count, type or version is invalid' USING ERRCODE = '23514';
    END IF;
    RETURN NULL;
END;
$$;

CREATE CONSTRAINT TRIGGER action_proposals_items_check
AFTER INSERT OR UPDATE ON action_proposals DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION assistant_validate_proposal_items();
CREATE CONSTRAINT TRIGGER proposal_items_count_check
AFTER INSERT ON proposal_items DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION assistant_validate_proposal_items();

CREATE FUNCTION assistant_validate_snapshot() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    proposal action_proposals%ROWTYPE;
    targets jsonb;
BEGIN
    IF NEW.proposal_id IS NULL THEN RETURN NEW; END IF;
    SELECT * INTO STRICT proposal FROM action_proposals WHERE proposal_id = NEW.proposal_id;
    SELECT COALESCE(jsonb_agg(jsonb_build_object(
        'target_type', target_type, 'target_id_history', target_id_history
    ) ORDER BY position), '[]'::jsonb) INTO targets FROM proposal_items
        WHERE proposal_id = NEW.proposal_id AND proposal_version = NEW.proposal_version;
    IF NEW.proposal_version > proposal.version
        OR NEW.proposal_snapshot->>'proposal_id' IS DISTINCT FROM proposal.proposal_id::text
        OR NEW.proposal_snapshot->'version' IS DISTINCT FROM to_jsonb(NEW.proposal_version)
        OR NEW.proposal_snapshot->>'action_type' IS DISTINCT FROM proposal.action_type
        OR jsonb_typeof(NEW.proposal_snapshot->'parameters') IS DISTINCT FROM 'object'
        OR NEW.proposal_snapshot->'targets' IS DISTINCT FROM targets
        OR NEW.proposal_snapshot->>'expires_at' IS NULL
    THEN
        RAISE EXCEPTION 'Message snapshot must match the version presented at insert'
            USING ERRCODE = '23514';
    END IF;
    IF NEW.proposal_version = proposal.version AND (
        NEW.proposal_snapshot->'parameters' IS DISTINCT FROM proposal.payload
        OR (NEW.proposal_snapshot->>'expires_at')::timestamptz IS DISTINCT FROM proposal.expires_at
    ) THEN
        RAISE EXCEPTION 'Current version snapshot must match its payload and expiry'
            USING ERRCODE = '23514';
    END IF;
    -- An older turn may be saved from RequestRecord.result.turn after an edit.
    -- Its immutable payload/expiry must be checked against that buffered turn
    -- by RequestStore; comparing against the current payload would corrupt it.
    PERFORM (NEW.proposal_snapshot->>'expires_at')::timestamptz;
    RETURN NEW;
END;
$$;

CREATE TRIGGER messages_snapshot_check BEFORE INSERT ON messages
FOR EACH ROW EXECUTE FUNCTION assistant_validate_snapshot();

CREATE FUNCTION assistant_guard_proposal_version() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    current_version integer;
BEGIN
    IF TG_TABLE_NAME = 'proposal_items' THEN
        SELECT version INTO current_version FROM action_proposals WHERE proposal_id = NEW.proposal_id;
        IF NEW.proposal_version IS DISTINCT FROM current_version THEN
            RAISE EXCEPTION 'Items may only be inserted for the current proposal version'
                USING ERRCODE = '23514';
        END IF;
    ELSE
        IF ROW(NEW.owner_id, NEW.action_type, NEW.created_at, NEW.proposal_id)
            IS DISTINCT FROM ROW(OLD.owner_id, OLD.action_type, OLD.created_at, OLD.proposal_id)
            OR (NEW.conversation_id IS DISTINCT FROM OLD.conversation_id AND (
                NEW.conversation_id IS NOT NULL OR EXISTS (
                    SELECT 1 FROM conversations WHERE conversation_id = OLD.conversation_id
                        AND deleted_at IS NULL
                )
            )) THEN
            RAISE EXCEPTION 'Proposal identity and owner are immutable' USING ERRCODE = '23514';
        END IF;
        IF ROW(NEW.version, NEW.payload, NEW.expires_at)
            IS DISTINCT FROM ROW(OLD.version, OLD.payload, OLD.expires_at) THEN
            IF OLD.status <> 'PENDING' OR NEW.status <> 'PENDING' OR NEW.version <> OLD.version + 1 THEN
                RAISE EXCEPTION 'Editing requires a pending proposal and the next version'
                    USING ERRCODE = '23514';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER action_proposals_version_guard BEFORE UPDATE ON action_proposals
FOR EACH ROW EXECUTE FUNCTION assistant_guard_proposal_version();
CREATE TRIGGER proposal_items_version_guard BEFORE INSERT ON proposal_items
FOR EACH ROW EXECUTE FUNCTION assistant_guard_proposal_version();

-- Services must still acquire row locks/CAS for whole-turn transactions and
-- check current photo availability, supported provinces and expiry before use.
-- Cross-domain ownership and processing_requests are supplied by migration 007.
