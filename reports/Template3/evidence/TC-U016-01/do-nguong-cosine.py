import os, sys, subprocess, json, io, base64, zipfile, random, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
def sh(c): print(c, flush=True); subprocess.run(c, shell=True, check=True)
sh("pip install -q timm==1.0.15 ftfy regex einops")
sh("git clone -q https://github.com/facebookresearch/perception_models /tmp/pe && git -C /tmp/pe checkout -q 3e352cca660658d4b5c90f42a7808b11469e4c66")
sys.path.insert(0, "/tmp/pe")
import torch
from PIL import Image
from core.vision_encoder.pe import CLIP
from core.vision_encoder.transforms import get_image_transform, get_text_tokenizer
from huggingface_hub import hf_hub_download
dev = "cuda" if torch.cuda.is_available() else "cpu"
print(dev, torch.__version__, torch.cuda.get_device_name(0) if dev == "cuda" else "")
M = "PE-Core-L14-336"
p = hf_hub_download("facebook/" + M, M + ".pt", revision="bafb0f76541d399057e980a25947f67acec76575")
model = CLIP.from_config(M, pretrained=True, checkpoint_path=p).float().eval().to(dev)
tok, tf = get_text_tokenizer(32), get_image_transform(model.image_size)
amp = lambda: torch.autocast(dev, dtype=torch.float16, enabled=dev == "cuda", cache_enabled=False)
@torch.inference_mode()
def T(texts):
    with amp(): return model.encode_text(tok(texts).to(dev), normalize=True).float()
@torch.inference_mode()
def I(ims):
    out = []
    for k in range(0, len(ims), 16):
        with amp(): out.append(model.encode_image(torch.stack([tf(i) for i in ims[k:k+16]]).to(dev), normalize=True).float())
    return torch.cat(out)
names = list(IMG)
V = I([Image.open(io.BytesIO(base64.b64decode(IMG[n]))).convert("RGB") for n in names])
out = {"device": dev, "project": {}}
qs = []
for w in ["beach", "sea", "ocean", "waterfall", "dog", "food", "car"]:
    a = ("an " if w[0] in "aeiou" else "a ") + w
    qs += [w, w.capitalize(), a, "the " + w, f"a photo of {w}", f"a photo of {a}", f"a photo of the {w}"]
qs += ["a beach at sunset", "a photo of a beach at sunset"]
S = T(qs) @ V.T
for q, r in zip(qs, S.tolist()): out["project"][q] = dict(zip(names, [round(x, 4) for x in r])); print(q, out["project"][q])
json.dump(out, open("result.json", "w"))
# COCO val2017, nhãn lấy từ câu mô tả do người viết
urllib.request.urlretrieve("http://images.cocodataset.org/annotations/annotations_trainval2017.zip", "/tmp/a.zip")
C = json.loads(zipfile.ZipFile("/tmp/a.zip").read("annotations/captions_val2017.json"))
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
    for _ in range(3):
        try: return i, Image.open(io.BytesIO(urllib.request.urlopen("http://images.cocodataset.org/val2017/" + fn[i], timeout=30).read())).convert("RGB")
        except Exception: pass
    return i, None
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
json.dump(out, open("result.json", "w"), indent=1)
