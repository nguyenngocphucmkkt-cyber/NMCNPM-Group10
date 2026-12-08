import numpy as np
from fastapi.testclient import TestClient
from .sandbox import A, ROOT, isolated, photo
from .test_search import send


def test_real_checkpoint_vectors_through_postgres():
    tr = ROOT / "demo/fixtures/queries/pe-core-shapes.npz"
    with np.load(tr, allow_pickle=False) as bundle, isolated() as (app, service), TestClient(app) as http:
        images, texts = bundle["images"], bundle["texts"]
        assert images.shape == texts.shape == (3, 1024)
        assert np.isfinite(images).all() and np.isfinite(texts).all()
        labels = bundle["labels"].tolist()
        translations = dict(zip(["hình tròn đỏ", "hình vuông xanh", "ngôi sao vàng"], labels, strict=True))

        class Recorded:
            revision = str(bundle["revision"])
            model = str(bundle["model"])

            def text(self, text):
                return texts[labels.index(text)].tolist()

        service.model = Recorded()
        service.translate = translations.__getitem__
        with service.connect() as db:
            for i, vec in enumerate(images):
                db.execute(
                    """INSERT INTO library_search_photos(photo_id,owner_id,lifecycle,metadata_status,
                    ocr_status,embedding_status,uploaded_at,model_name,model_version,embedding) VALUES
                    (%s,%s,'ACTIVE','SUCCEEDED','SUCCEEDED','SUCCEEDED',now(),%s,%s,%s::vector)""",
                    (photo(101 + i), A, service.model.model, service.model.revision, str(vec.tolist())),
                )
        for i, vietnamese in enumerate(translations):
            data = send(http, {"contentText": vietnamese}).json()
            assert data["items"] and data["items"][0]["photoId"] == str(photo(101 + i)), data
