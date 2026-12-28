# Картинки для соцсетей (1200x630) по src/og_list.json -> assets/img/og/<key>.jpg. Запуск: python3 src/render_brand.py
import asyncio, base64, hashlib, json, pathlib, re
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
F = ROOT / "assets/fonts"; S3 = ROOT / "assets/img/3d"
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
MARK = re.search(r"MARK = '(.*?)'\n", (ROOT / "src/build.py").read_text("utf-8")).group(1)
CSS = f"""
@font-face{{font-family:M;src:url(data:font/woff2;base64,{b64(F / 'mf-cyrillic-800.woff2')})}}
@font-face{{font-family:M;src:url(data:font/woff2;base64,{b64(F / 'mf-latin-800.woff2')});unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#f1f3f9;font-family:M;color:#10131c;position:relative;overflow:hidden}}
.p{{position:absolute;right:-40px;bottom:-30px;width:760px}}
.b{{position:absolute;left:56px;top:46px;display:flex;align-items:center;gap:18px;font-size:38px;line-height:1;letter-spacing:-.03em}}
.b svg{{width:72px;height:72px}}.b b{{color:#0a3fe0;font-weight:800}}
h1{{position:absolute;left:56px;top:150px;width:1088px;line-height:1;letter-spacing:-.045em;font-weight:800}}
.t{{position:absolute;left:56px;bottom:52px;font-size:42px;line-height:1;letter-spacing:-.03em;background:#0a3fe0;color:#fff;padding:20px 32px 22px;border-radius:99px}}
"""
SC = json.loads((ROOT / "src/scene.json").read_text())
def pic(key):
    k = "daur-manip" if key.startswith("manipulyator") or key == "2v1" else "daur-evak"
    return b64(S3 / f"{k}-{SC[k][1]}.webp")
nb = lambda t: re.sub(r"(?<![А-Яа-я])([А-Яа-я]{1,3}) ", "\\1\u00a0", t).replace(" —", "\u00a0—")
def html(title, key):
    fs = 92 if len(title) <= 19 else 76 if len(title) <= 40 else 62
    return f"""<html><head><style>{CSS}</style></head><body><img class="p" src="data:image/webp;base64,{pic(key)}">
<div class="b">{MARK}<div>Эвакуатор <b>Даур</b></div></div><h1 style="font-size:{fs}px">{nb(title)}</h1><div class="t">8 777 530 71 09</div></body></html>"""
async def main():
    og = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
    cache_f = OUT / ".cache.json"; cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    ih = hashlib.md5((CSS + pic("home") + pic("2v1")).encode()).hexdigest()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 630}); n = 0
        for url, (key, title) in og.items():
            h = hashlib.md5((ih + key + title).encode()).hexdigest()
            if cache.get(key) == h and (OUT / f"{key}.jpg").exists(): continue
            await pg.set_content(html(title, key)); await pg.wait_for_timeout(80)
            await pg.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=86); cache[key] = h; n += 1
        await b.close()
    cache_f.write_text(json.dumps(cache)); print("og rendered:", n)
asyncio.run(main())
