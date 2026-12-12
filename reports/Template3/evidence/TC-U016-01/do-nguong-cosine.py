"""Reproduce the recorded comparison with a preconfigured PE-Core environment."""
import argparse
import json
import os
import random
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--images", type=Path, default=Path(__file__).resolve().parents[4] / "demo/fixtures/images/natural")
parser.add_argument("--annotations", type=Path, help="Local COCO captions_val2017.json")
parser.add_argument("--coco-images", type=Path, help="Local COCO val2017 directory")
parser.add_argument("--project-only", action="store_true")
parser.add_argument("--batch-size", type=int, default=1)
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
if args.batch_size < 1:
    parser.error("batch size must be positive")

import torch
from PIL import Image
from core.vision_encoder.pe import CLIP
from core.vision_encoder.transforms import get_image_transform, get_text_tokenizer
from huggingface_hub import hf_hub_download
dev = "cuda" if torch.cuda.is_available() else "cpu"
print(dev, torch.__version__, torch.cuda.get_device_name(0) if dev == "cuda" else "")
M = "PE-Core-L14-336"
p = os.getenv("MODEL_CHECKPOINT") or hf_hub_download("facebook/" + M, M + ".pt", revision="bafb0f76541d399057e980a25947f67acec76575")
model = CLIP.from_config(M, pretrained=True, checkpoint_path=p).float().eval().to(dev)
tok, tf = get_text_tokenizer(32), get_image_transform(model.image_size)
amp = lambda: torch.autocast(dev, dtype=torch.float16, enabled=dev == "cuda", cache_enabled=False)
@torch.inference_mode()
def T(texts):
    with amp(): return model.encode_text(tok(texts).to(dev), normalize=True).float()
@torch.inference_mode()
def I(ims):
    out = []
    for k in range(0, len(ims), args.batch_size):
        with amp(): out.append(model.encode_image(torch.stack([tf(i) for i in ims[k:k+args.batch_size]]).to(dev), normalize=True).float())
    return torch.cat(out)
paths = sorted(args.images.glob("*.jpg"))
if not paths:
    raise SystemExit(f"No project JPEGs in {args.images}")
names = [path.name for path in paths]
V = I([Image.open(path).convert("RGB") for path in paths])
out = {"device": dev, "project": {}}
qs = []
for w in ["beach", "sea", "ocean", "waterfall", "dog", "food", "car"]:
    a = ("an " if w[0] in "aeiou" else "a ") + w
    qs += [w, w.capitalize(), a, "the " + w, f"a photo of {w}", f"a photo of {a}", f"a photo of the {w}"]
qs += ["a beach at sunset", "a photo of a beach at sunset"]
S = T(qs) @ V.T
for q, r in zip(qs, S.tolist()): out["project"][q] = dict(zip(names, [round(x, 4) for x in r])); print(q, out["project"][q])
args.output.write_text(json.dumps(out, indent=2), encoding="utf-8")
if args.project_only:
    raise SystemExit(0)
# COCO val2017, nhãn lấy từ câu mô tả do người viết
if not args.annotations or not args.coco_images:
    parser.error("Full evaluation needs --annotations and --coco-images")
C = json.loads(args.annotations.read_bytes())

cap, fn = {}, {i["id"]: i["file_name"] for i in C["images"]}
for a in C["annotations"]: cap.setdefault(a["image_id"], []).append(a["caption"].lower())
W = {"beach": "beach", "ocean": "ocean|sea", "food": "food|meal|dish|plate", "dog": "dog|puppy", "cat": "cat|kitten", "car": "car", "motorcycle": "motorcycle|motorbike",
     "mountain": "mountain", "flower": "flower", "tree": "tree", "street": "street|road", "boat": "boat|ship", "snow": "snow|ski|snowy", "pizza": "pizza", "cake": "cake",
     "bird": "bird", "horse": "horse", "train": "train", "bicycle": "bicycle|bike", "airplane": "airplane|plane|jet", "elephant": "elephant", "kitchen": "kitchen", "coffee": "coffee", "river": "river", "sunset": "sunset", "bridge": "bridge"}
def hit(i, w, need): return sum(bool(re.search(rf"\b({W[w]})(e?s)?\b", c)) for c in cap[i]) >= need
random.seed(7); ids = sorted(cap); use = set(random.sample(ids, 500))
for w in W:
    pos = [i for i in ids if hit(i, w, 3)]
    use |= set(random.sample(pos, min(20, len(pos))))
use = sorted(use)
def get(i):
    path = args.coco_images / fn[i]
    with Image.open(path) as image:
        return i, image.convert("RGB")

with ThreadPoolExecutor(16) as ex: got = [(i, m) for i, m in ex.map(get, use) if m is not None]
print("images", len(got)); ids2 = [i for i, _ in got]; V2 = I([m for _, m in got]).cpu()
art = lambda w: w if w in ("food", "snow", "coffee") else ("an " if w[0] in "aeiou" else "a ") + w
F = {"bare": lambda w: w, "Bare": lambda w: w.capitalize(), "article": art, "photo bare": lambda w: f"a photo of {w}", "photo article": lambda w: f"a photo of {art(w)}"}
E = {k: T([f(w) for w in W]).cpu() for k, f in F.items()}
norm = lambda x: x / x.norm(dim=-1, keepdim=True)
E["avg(bare,photo bare)"] = norm(E["bare"] + E["photo bare"]); E["avg(article,photo article)"] = norm(E["article"] + E["photo article"])
out["coco"] = {}
for k, e in E.items():
    sc = e @ V2.T; rows = {}
    for j, w in enumerate(W):
        P = torch.tensor([hit(i, w, 3) for i in ids2]); N = torch.tensor([not hit(i, w, 1) for i in ids2])
        rows[w] = {"pos": int(P.sum()), "recall": {str(t): round((sc[j][P] >= t).float().mean().item(), 3) for t in (.16, .17, .18, .19, .20, .21, .22)},
                   "false": {str(t): int((sc[j][N] >= t).sum()) for t in (.16, .17, .18, .19, .20, .21, .22)}, "neg": int(N.sum())}
    out["coco"][k] = rows
    tot = sum(r["pos"] for r in rows.values())
    for t in ("0.16","0.17", "0.18", "0.19", "0.2", "0.21", "0.22"):
        R = sum(r["recall"][t] * r["pos"] for r in rows.values()) / tot; X = sum(r["false"][t] for r in rows.values()); Nn = sum(r["neg"] for r in rows.values())
        print(f"{k:28s} t={t} recall={R:.3f} false={X}/{Nn}", "worst", sorted((r["recall"][t], w) for w, r in rows.items())[:4])
args.output.write_text(json.dumps(out, indent=2), encoding="utf-8")
