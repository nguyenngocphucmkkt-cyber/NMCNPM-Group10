-- Cross-domain FKs to users and photos (ON DELETE SET NULL) are installed by 007.
CREATE TABLE search_records (
    search_id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    query_text text,
    ocr_keyword text,
    filters jsonb NOT NULL DEFAULT '{}' CHECK (jsonb_typeof(filters) = 'object'),
    status text NOT NULL CHECK (status IN ('COMPLETE','PARTIAL','EMPTY','FAILED')),
    missing text[] NOT NULL DEFAULT '{}',
    created_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX search_owner_recent ON search_records (owner_id, created_at DESC, search_id);
CREATE TABLE search_results (
    search_id uuid NOT NULL REFERENCES search_records ON DELETE CASCADE,
    position smallint NOT NULL CHECK (position BETWEEN 1 AND 100),
    photo_id uuid,
    photo_id_history uuid NOT NULL,
    PRIMARY KEY (search_id, position),
    UNIQUE (search_id, photo_id_history),
    CHECK (photo_id IS NULL OR photo_id = photo_id_history)
);

CREATE FUNCTION keep_search_result_identity() RETURNS trigger LANGUAGE plpgsql AS $identity$
BEGIN
    IF (NEW.search_id, NEW.position, NEW.photo_id_history)
        IS DISTINCT FROM (OLD.search_id, OLD.position, OLD.photo_id_history) THEN
        RAISE EXCEPTION 'Search history identity is immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$identity$;
CREATE TRIGGER search_result_identity BEFORE UPDATE ON search_results
FOR EACH ROW EXECUTE FUNCTION keep_search_result_identity();
