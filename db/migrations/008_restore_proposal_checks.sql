-- pg_restore loads rows with an empty search_path. The CHECK on action_proposals
-- invokes this function while loading data, before triggers and indexes are restored.
DO $migration$
BEGIN
    EXECUTE format(
        'ALTER FUNCTION %I.assistant_valid_payload(text, jsonb) SET search_path TO pg_catalog, %I',
        current_schema(), current_schema()
    );
END
$migration$;
