"""Evaluate two fixed PE-Core text prompts against the group's pilot and independent images.

Usage from the repo root with services/model and the pinned perception_models on PYTHONPATH:
python -m services.backend.tests.search.compare_prompts PILOT.zip scikit_image-0.25.2-....whl output.json
The wheel supplies packaged images only. Translation inputs are frozen to isolate retrieval.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

HOLDOUT = {
    "astronaut.png": "astronaut in a spacesuit", "coffee.png": "cup of coffee",
    "chelsea.png": "cat", "coins.png": "coins", "rocket.jpg": "rocket on a launch pad",
    "motorcycle_left.png": "motorcycle", "brick.png": "brick wall",
}
NEGATIVE = ("beach", "waterfall", "soccer field")


def pil(data):
    with Image.open(io.BytesIO(data)) as image:
        return image.convert("RGB")


def pilot(archive):
    with ZipFile(archive) as z:
        images = {item["id"]: z.read(item["file"]) for item in json.loads(z.read("dataset.json"))}
        queries = {item["id"]: item["translation"] for item in map(json.loads, z.read("translations.jsonl").splitlines())}
        rows = list(csv.DictReader(z.read("scores.csv").decode("utf-8-sig").splitlines()))
    labels = {(row["query_id"], row["image_id"]): int(row["relevant"]) for row in rows}
    if set(labels) != {(q, i) for q in queries for i in images}:
        raise ValueError("Missing labels in pilot")
    return images, queries, labels


def holdout(wheel):
    with ZipFile(wheel) as z:
        images = {name: z.read("skimage/data/" + name) for name in HOLDOUT}
    queries = {text: text for text in (*HOLDOUT.values(), *NEGATIVE)}
    labels = {(q, i): int(HOLDOUT[i] == q) for q in queries for i in images}
    return images, queries, labels


def evaluate(model, images, queries, labels):
    def vector(value, is_image=False):
        v = np.array(model.encode(value, image=is_image)["vector"], dtype=np.float64)
        return v / np.linalg.norm(v)

    vectors = {i: vector(pil(data), True) for i, data in images.items()}
    runs = {}
    for prompt in ("{}", "a photo of {}"):
        tp = fp = fn = 0
        examples = []
        for key, term in queries.items():
            embedding = vector(prompt.format(term))
            hits = sorted(((i, float(v @ embedding)) for i, v in vectors.items()), key=lambda x: -x[1])
            for i, score in hits:
                correct, returned = labels[key, i], score >= 0.16
                tp += int(correct and returned)
                fp += int(not correct and returned)
                fn += int(correct and not returned)
            examples.append(dict(query=key, english=term, ranked=[
                dict(image=i, score=round(score, 6), relevant=bool(labels[key, i])) for i, score in hits]))
        runs[prompt] = dict(true_positive=tp, false_positive=fp, false_negative=fn, queries=examples)
    return runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pilot_zip", "holdout_wheel", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    from encoder import Encoder
    model = Encoder()
    first, second = pilot(args.pilot_zip), holdout(args.holdout_wheel)
    fingerprints = [{hashlib.sha256(data).digest() for data in images.values()} for images, _, _ in (first, second)]
    if fingerprints[0] & fingerprints[1]:
        raise ValueError("Repeated holdout image")
    result = dict(model=model.revision, gpu=model.torch.cuda.get_device_name(0), threshold=0.16,
                  pilot=evaluate(model, *first), holdout=evaluate(model, *second))
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
