-- 007 · Ràng buộc liên miền, chạy sau khi đủ bảng 001-006.
-- Căn cứ: Template2 §4.2; danh sách FK do từng chủ bảng ghi trong INTEGRATION/README của module.

-- 1. Chủ sở hữu -------------------------------------------------------------------------------
ALTER TABLE albums ADD CONSTRAINT albums_owner_fk
    FOREIGN KEY (owner_id) REFERENCES users(user_id);
ALTER TABLE conversations ADD CONSTRAINT conversations_owner_fk
    FOREIGN KEY (owner_id) REFERENCES users(user_id);
ALTER TABLE action_proposals ADD CONSTRAINT action_proposals_owner_fk
    FOREIGN KEY (owner_id) REFERENCES users(user_id);
ALTER TABLE search_records ADD CONSTRAINT search_records_owner_fk
    FOREIGN KEY (owner_id) REFERENCES users(user_id);

-- 2. Ảnh: xóa ảnh gỡ liên kết album; lịch sử giữ mã ảnh cũ, chỉ bỏ liên kết sống ---------------
ALTER TABLE album_photos ADD CONSTRAINT album_photos_photo_fk
    FOREIGN KEY (photo_id) REFERENCES photos(photo_id) ON DELETE CASCADE;
ALTER TABLE search_results ADD CONSTRAINT search_results_photo_fk
    FOREIGN KEY (photo_id) REFERENCES photos(photo_id) ON DELETE SET NULL;
CREATE INDEX search_results_photo_idx ON search_results (photo_id);
ALTER TABLE conversation_results ADD CONSTRAINT conversation_results_photo_fk
    FOREIGN KEY (photo_id) REFERENCES photos(photo_id) ON DELETE SET NULL;

-- 3. Yêu cầu xử lý ----------------------------------------------------------------------------
-- Trì hoãn tới commit: service giữ requestId trước rồi mới đọc hội thoại, nên hội thoại không
-- tồn tại hoặc của người khác phải trả 404 của service chứ không phải lỗi FK.
ALTER TABLE conversations ADD CONSTRAINT conversations_owner_id_unique UNIQUE (owner_id, conversation_id);
ALTER TABLE processing_requests ADD CONSTRAINT processing_requests_conversation_fk
    FOREIGN KEY (owner_id, conversation_id) REFERENCES conversations(owner_id, conversation_id)
    ON DELETE SET NULL (conversation_id) DEFERRABLE INITIALLY DEFERRED;
ALTER TABLE processing_requests ADD CONSTRAINT processing_requests_proposal_fk
    FOREIGN KEY (owner_id, proposal_id) REFERENCES action_proposals(owner_id, proposal_id)
    ON DELETE RESTRICT;

CREATE FUNCTION requests_keep_identity() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF ROW(NEW.owner_id, NEW.request_id, NEW.request_type, NEW.input, NEW.input_hash,
           NEW.proposal_id, NEW.proposal_version, NEW.created_at)
        IS DISTINCT FROM
       ROW(OLD.owner_id, OLD.request_id, OLD.request_type, OLD.input, OLD.input_hash,
           OLD.proposal_id, OLD.proposal_version, OLD.created_at)
        OR (OLD.result_ref IS NOT NULL
            AND ROW(NEW.result_type, NEW.result_ref) IS DISTINCT FROM ROW(OLD.result_type, OLD.result_ref))
    THEN
        RAISE EXCEPTION 'Request input and assigned result are immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER processing_requests_keep_identity BEFORE UPDATE ON processing_requests
FOR EACH ROW EXECUTE FUNCTION requests_keep_identity();

-- 4. Cùng chủ sở hữu giữa các miền ------------------------------------------------------------
-- Các bảng liên kết không có owner_id (T2 §4.2.10, §4.2.12, §4.2.15, §4.2.17) nên kiểm bằng trigger.
CREATE FUNCTION links_require_same_owner() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    expected uuid;
BEGIN
    IF NEW.photo_id IS NULL THEN RETURN NEW; END IF;
    IF TG_TABLE_NAME = 'album_photos' THEN
        SELECT owner_id INTO expected FROM albums WHERE album_id = NEW.album_id;
    ELSIF TG_TABLE_NAME = 'search_results' THEN
        SELECT owner_id INTO expected FROM search_records WHERE search_id = NEW.search_id;
    ELSE
        SELECT owner_id INTO expected FROM conversations WHERE conversation_id = NEW.conversation_id;
    END IF;
    IF expected IS NOT NULL AND EXISTS (
        SELECT 1 FROM photos WHERE photo_id = NEW.photo_id AND owner_id <> expected
    ) THEN
        RAISE EXCEPTION 'Photo must belong to the same owner' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER album_photos_same_owner BEFORE INSERT OR UPDATE ON album_photos
FOR EACH ROW EXECUTE FUNCTION links_require_same_owner();
CREATE TRIGGER search_results_same_owner BEFORE INSERT OR UPDATE ON search_results
FOR EACH ROW EXECUTE FUNCTION links_require_same_owner();
CREATE TRIGGER conversation_results_same_owner BEFORE INSERT OR UPDATE ON conversation_results
FOR EACH ROW EXECUTE FUNCTION links_require_same_owner();

CREATE FUNCTION proposal_items_require_same_owner() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    expected uuid;
BEGIN
    SELECT owner_id INTO expected FROM action_proposals WHERE proposal_id = NEW.proposal_id;
    IF (NEW.target_type = 'photo' AND EXISTS (
            SELECT 1 FROM photos WHERE photo_id = NEW.target_id_history AND owner_id <> expected))
        OR (NEW.target_type = 'album' AND EXISTS (
            SELECT 1 FROM albums WHERE album_id = NEW.target_id_history AND owner_id <> expected))
    THEN
        RAISE EXCEPTION 'Proposal target must belong to the same owner' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
CREATE TRIGGER proposal_items_same_owner BEFORE INSERT ON proposal_items
FOR EACH ROW EXECUTE FUNCTION proposal_items_require_same_owner();

-- 5. Backend là điểm truy cập dữ liệu duy nhất, giống 001-003 ---------------------------------
-- Thiếu RLS thì Data API của Supabase cho phép khóa anon đọc các bảng này trong schema public.
ALTER TABLE albums ENABLE ROW LEVEL SECURITY;
ALTER TABLE album_photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE search_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE search_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversation_results ENABLE ROW LEVEL SECURITY;
ALTER TABLE action_proposals ENABLE ROW LEVEL SECURITY;
ALTER TABLE proposal_items ENABLE ROW LEVEL SECURITY;
