# Рендеры (папка с PNG) -> assets/img/3d/*.webp и src/scene.json. Запуск: python3 tools/compose.py /tmp/r3/f
import json, math, pathlib, sys
from PIL import Image
F = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parent.parent; O = R / "assets/img/3d"; O.mkdir(parents=True, exist_ok=True)
for f in O.glob("*.webp"): f.unlink()
def save(im, n, ws, q=84):
    out = []; al = im.getchannel("A").point(lambda v: max(0, round((v - 9) * 255 / 246))); im = im.copy(); im.putalpha(al)
    for w in ws:
        w = min(w, im.width); h = round(im.height * w / im.width); (im.resize((w, h), Image.LANCZOS) if w != im.width else im).save(O / f"{n}-{w}.webp", "WEBP", quality=q, alpha_quality=90, method=6); out.append(w)
    return sorted(set(out))
def fade(im, m):   # тень плавно сходит на нет у краёв кадра
    from PIL import ImageChops
    w, h = im.size; r = lambda n: [min(255, round(255 * min(i, n - 1 - i) / m)) for i in range(n)]
    a = Image.new("L", (w, 1)); a.putdata(r(w)); b = Image.new("L", (1, h)); b.putdata(r(h))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel("A"), ImageChops.multiply(a.resize((w, h)), b.resize((w, h))))); return im
info = {"svc": {}}
from PIL import ImageEnhance
def rich(im): a = im.getchannel("A"); o = ImageEnhance.Color(im.convert("RGB")).enhance(1.18); o = o.convert("RGBA"); o.putalpha(a); return o
def lite(im):   # тень светлее
    r, g, b, a = im.split(); from PIL import ImageChops as C, ImageMath
    import numpy as np; q = np.array(im); d = (q[..., :3].max(-1) < 60) & (q[..., 3] < 235); q[..., 3] = np.where(d, (q[..., 3] * .55).astype("uint8"), q[..., 3]); return Image.fromarray(q)
for k in ("evak", "manip"):
    im = fade(rich(lite(Image.open(F / f"daur-{k}.png").convert("RGBA"))), 130); info["size"] = list(im.size); info["daur-" + k] = save(im, "daur-" + k, (800, 1300, 2000), 84)
info["karta"] = save(rich(Image.open(F / "karta.png").convert("RGBA")), "karta", (800, 1300, 2000))
(R / "src/scene.json").write_text(json.dumps(info, indent=0)); print("KB:", sum(f.stat().st_size for f in O.glob("*.webp")) // 1024)
