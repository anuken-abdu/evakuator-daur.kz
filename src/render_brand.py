# Иконки и картинки для соцсетей. Запуск после сборки: python3 src/render_brand.py
import asyncio, base64, json, pathlib, re
from PIL import Image
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "assets"; OUT = A / "img/og"; OUT.mkdir(parents=True, exist_ok=True)
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
FONT = "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(A / 'fonts' / f)}){r}}}" for n, f, r in (
    ("D", "dela-cyr.woff2", ""), ("D", "dela-lat.woff2", ";unicode-range:U+0000-00FF"), ("D", "dela-lat.woff2", ";unicode-range:U+2000-206F"), ("G", "golos-cyr.woff2", ";font-weight:400 900")))
BASE = f"<style>{FONT}*{{margin:0;box-sizing:border-box}}body{{background:#d8180e;color:#fff;font-family:D;overflow:hidden;position:relative}}"
nb = lambda t: re.sub(r"(?<![А-Яа-я])([А-Яа-я]{1,3}) ", "\\1\u00a0", t).replace(" — ", "\u00a0—\u00a0")
def icon(k): return BASE + f"</style><body style='width:512px;height:512px'><svg width='512' height='512' viewBox='0 0 512 512'><g transform='translate(256 278) scale({k}) rotate(-8)'><rect x='-420' y='128' width='840' height='44' fill='#111'/><text x='0' y='69' text-anchor='middle' font-family='D' font-size='350' fill='#fff'>Д</text></g></svg></body>"
def og(t, key):
    fs = 92 if len(t) <= 22 else 78 if len(t) <= 34 else 64; m = key.startswith("manipulyator") or key == "2v1"
    deco = '<svg style="position:absolute;left:60px;top:0" width="760" height="190" viewBox="0 0 760 190"><path d="M380-20V74" stroke="#fff" stroke-width="7"/><g transform="translate(380 80)" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"><path d="M0-6v14a11 11 0 1 1-12 11"/></g><path d="M384 114 8 180M384 114l368 66" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>' if m else \
        '<svg style="position:absolute;inset:0" width="1200" height="630"><path d="M0 630V600L1200 430V630z" fill="#fff"/><path d="M0 586 1200 416V440L0 610z" fill="#111"/></svg>'
    return BASE + f"body{{width:1200px;height:630px}}</style><body>{deco}<div style='position:absolute;left:62px;top:{52 if not m else 540}px;font:700 34px/1.2 G'>Эвакуатор Даур</div><div style='position:absolute;left:60px;top:{196 if m else 112}px;width:1080px;font-size:{fs}px;line-height:1.08'>{nb(t)}</div><div style='position:absolute;right:60px;bottom:52px;font-size:52px;line-height:1;color:{'#fff' if m else '#111'}'>8 777 530 71 09</div></body>"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={"width": 512, "height": 512})
        for n, k in (("icon-512", 1), ("icon-maskable-512", .8)):
            await g.set_content(icon(k)); await g.wait_for_timeout(200); await g.screenshot(path=str(A / f"{n}.png"))
        await g.set_viewport_size({"width": 1200, "height": 630}); L = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
        for key, t in L.values():
            await g.set_content(og(t, key)); await g.wait_for_timeout(60); await g.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=88)
        await b.close(); print("og:", len(L))
    im = Image.open(A / "icon-512.png").convert("RGB")
    for n, z in (("icon-192", 192), ("apple-touch-icon", 180), ("favicon-32", 32)): im.resize((z, z), Image.LANCZOS).save(A / f"{n}.png")
    im.save(A / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)]); im.resize((640, 640)).save(A / "img/bot.jpg", quality=90)
asyncio.run(main())
