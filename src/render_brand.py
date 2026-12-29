# Иконки и картинки для соцсетей. Запуск после сборки: python3 src/render_brand.py
import asyncio, base64, json, pathlib, re
from PIL import Image
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "assets"; OUT = A / "img/og"; OUT.mkdir(parents=True, exist_ok=True)
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
FONT = "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(A / 'fonts' / f)}){r}}}" for n, f, r in (
    ("D", "dela-cyr.woff2", ""), ("D", "dela-lat.woff2", ";unicode-range:U+0000-00FF"), ("D", "dela-lat.woff2", ";unicode-range:U+2000-206F"), ("G", "golos-cyr.woff2", ";font-weight:400 900")))
K, L = "#080d0d", "#9fee03"; LG = b64(ROOT / "src/logo.png")
BASE = f"<style>{FONT}*{{margin:0;box-sizing:border-box}}body{{background:{K};color:#fff;font-family:D;overflow:hidden;position:relative}}"
nb = lambda t: re.sub(r"(?<![А-Яа-я])([А-Яа-я]{1,3}) ", "\\1\u00a0", t).replace(" — ", "\u00a0—\u00a0")
def og(t, key):
    fs = 88 if len(t) <= 22 else 74 if len(t) <= 34 else 62
    return BASE + f"body{{width:1200px;height:630px}}</style><body><svg style='position:absolute;inset:0' width='1200' height='630'><path d='M0 604 1200 446V630H0z' fill='{L}'/></svg><img src='data:image/png;base64,{LG}' style='position:absolute;left:56px;top:40px;width:128px'><div style='position:absolute;left:206px;top:84px;font-size:32px;line-height:1.2'>Эвакуатор <span style='color:{L}'>Даур</span></div><div style='position:absolute;left:58px;top:198px;width:1084px;font-size:{fs}px;line-height:1.08'>{nb(t)}</div><div style='position:absolute;right:58px;bottom:44px;font-size:52px;line-height:1;color:{K}'>8 777 530 71 09</div></body>"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); g = await b.new_page(viewport={"width": 1200, "height": 630})
        L = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
        for key, t in L.values():
            await g.set_content(og(t, key)); await g.wait_for_timeout(60); await g.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=88)
        # значок вкладки рисуем отдельно (src/favicon.svg): логотип целиком в 16 px не читается
        sv = (ROOT / "src/favicon.svg").read_text(); ims = []
        for z in (48, 32, 16):
            await g.set_viewport_size({"width": z, "height": z}); await g.set_content("<style>*{margin:0}svg{display:block;width:100vw;height:100vh}</style>" + sv)
            await g.screenshot(path=str(OUT / "_f.png"), omit_background=True); ims.append(Image.open(OUT / "_f.png").convert("RGBA").copy())
        (OUT / "_f.png").unlink(); ims[1].save(A / "favicon-32.png"); (A / "favicon.svg").write_text(sv)
        ims[0].save(A / "favicon.ico", sizes=[(48, 48), (32, 32), (16, 16)], append_images=ims[1:])
        await b.close(); print("og:", len(L))
    lg = Image.open(ROOT / "src/logo.png").convert("RGBA")
    def icon(z, k):
        im = Image.new("RGB", (z, z), (8, 13, 13)); d = round(z * k); x = lg.resize((d, d), Image.LANCZOS); im.paste(x, ((z - d) // 2,) * 2, x); return im
    icon(512, .97).save(A / "icon-512.png"); icon(512, .78).save(A / "icon-maskable-512.png"); icon(192, .97).save(A / "icon-192.png"); icon(180, .94).save(A / "apple-touch-icon.png")
    icon(640, .92).save(A / "img/bot.jpg", quality=92)

asyncio.run(main())
