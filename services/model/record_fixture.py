"""Record genuine PE-Core vectors on three reproducible, synthetic drawings (no private photos)."""

import argparse
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from encoder import Encoder, MODEL

LABELS = ["a red circle", "a blue square", "a yellow star"]


def drawing(i):
    image = Image.new("RGB", (336, 336), "white")
    draw = ImageDraw.Draw(image)
    if i == 0:
        draw.ellipse((55, 55, 281, 281), fill="#e32323")
    elif i == 1:
        draw.rectangle((64, 64, 272, 272), fill="#244ae5")
    else:
        pts = [
            (
                168 + int((124 if j % 2 == 0 else 54) * math.cos(math.pi * j / 5 - math.pi / 2)),
                168 + int((124 if j % 2 == 0 else 54) * math.sin(math.pi * j / 5 - math.pi / 2)),
            )
            for j in range(10)
        ]
        draw.polygon(pts, fill="#ffcf00")
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    encoder = Encoder()
    images = np.asarray(
        [encoder.encode(drawing(i), image=True)["vector"] for i in range(3)], dtype="float32"
    )
    texts = np.asarray([encoder.encode(v)["vector"] for v in LABELS], dtype="float32")
    np.savez_compressed(
        args.output, images=images, texts=texts, labels=LABELS, revision=encoder.revision, model=MODEL
    )
    print(
        json.dumps(
            {
                "expected": [0, 1, 2],
                "rank1": (texts @ images.T).argmax(axis=1).tolist(),
                "dimensions": list(images.shape),
                "revision": encoder.revision,
            }
        )
    )


if __name__ == "__main__":
    main()
