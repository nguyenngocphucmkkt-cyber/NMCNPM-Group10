-- Template2 4.2.9-10. The shared runner supplies the outer transaction.
-- Cross-domain FKs/owner checks are reserved for migration 007 (see INTEGRATION).

CREATE FUNCTION albums_valid_name(value text) RETURNS boolean
LANGUAGE sql IMMUTABLE PARALLEL SAFE
AS $$
    -- Match Python str.strip() whitespace, including NBSP and Unicode spaces.
    SELECT value IS NOT NULL
       AND char_length(value) BETWEEN 1 AND 255
       AND value = btrim(value,
           chr(9)||chr(10)||chr(11)||chr(12)||chr(13)||
           chr(28)||chr(29)||chr(30)||chr(31)||chr(32)||chr(133)||chr(160)||
           chr(5760)||chr(8192)||chr(8193)||chr(8194)||chr(8195)||chr(8196)||
           chr(8197)||chr(8198)||chr(8199)||chr(8200)||chr(8201)||chr(8202)||
           chr(8232)||chr(8233)||chr(8239)||chr(8287)||chr(12288));
$$;

CREATE TABLE albums (
    album_id uuid PRIMARY KEY,
    owner_id uuid NOT NULL,
    name varchar(255) COLLATE "C" NOT NULL,
    created_at timestamptz NOT NULL,
    CONSTRAINT albums_name_valid CHECK (albums_valid_name(name)),
    CONSTRAINT albums_owner_name_unique UNIQUE (owner_id, name)
);

CREATE INDEX albums_owner_created_idx ON albums (owner_id, created_at DESC, album_id);

CREATE TABLE album_photos (
    album_id uuid NOT NULL REFERENCES albums(album_id) ON DELETE CASCADE,
    photo_id uuid NOT NULL,
    added_at timestamptz NOT NULL,
    PRIMARY KEY (album_id, photo_id)
);

CREATE INDEX album_photos_order_idx ON album_photos (album_id, added_at, photo_id);
CREATE INDEX album_photos_photo_idx ON album_photos (photo_id);
