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
def hook(x, y, k): return f"<g transform='translate({x} {y}) scale({k})' fill='none' stroke='#fff' stroke-width='7' stroke-linecap='round'><path d='M0-6v14a11 11 0 1 1-12 11'/></g>"
def logo(x, y, w): return f"<img src='data:image/png;base64,{LG}' style='position:absolute;left:{x}px;top:{y}px;width:{w}px'>"
def city(x, y, fs): return f"<div style='position:absolute;right:{x}px;top:{y}px;font-size:{fs}px;line-height:1;color:{L}'>в\u00a0Таразе</div>"
def T(x, y, w, t, extra=""): return f"<text x='{x}' y='{y}' textLength='{w}' lengthAdjust='spacingAndGlyphs' font-family='D' font-size='{w / {'ЭВАКУАТОР': 8.244, 'МАНИПУЛЯТОР': 9.57}[t]:.1f}' fill='#fff' {extra}>{t}</text>"
# три главных баннера: крупное слово как груз, без телефона и мелкого текста
def banner(key):
    svg = lambda b: BASE + f"body{{width:1200px;height:630px}}svg{{position:absolute;inset:0}}</style><body><svg width='1200' height='630'>{b[0]}</svg>{b[1]}</body>"
    if key == "home":
        return svg((f"<path d='M800-20V16' stroke='#fff' stroke-width='7'/>{hook(800, 22, 1.1)}<path d='M804 58 462 124M804 58l338 66' stroke='#fff' stroke-width='6' stroke-linecap='round'/>{T(450, 200, 700, 'МАНИПУЛЯТОР')}"
                    f"<g transform='rotate(-8 20 545)'><rect x='-300' y='552' width='1700' height='24' fill='{L}'/>{T(34, 545, 1060, 'ЭВАКУАТОР')}</g>", logo(48, 36, 232) + city(52, 536, 62)))
    if key == "evakuator":
        return svg((f"<g transform='rotate(-8 20 530)'><rect x='-300' y='538' width='1700' height='30' fill='{L}'/>{T(40, 530, 1112, 'ЭВАКУАТОР')}</g>", logo(48, 40, 236) + city(52, 510, 84)))
    return svg((f"<path d='M600-20V34' stroke='#fff' stroke-width='9'/>{hook(600, 42, 1.6)}<path d='M606 94 60 232M606 94l534 138' stroke='#fff' stroke-width='8' stroke-linecap='round'/>{T(46, 338, 1108, 'МАНИПУЛЯТОР')}<path d='M0 630V606L1200 606V630z' fill='{L}'/>", logo(48, 384, 196) + city(52, 440, 84)))
def og(t, key):
    if key in ("home", "evakuator", "manipulyator"): return banner(key)
    fs = 92 if len(t) <= 22 else 78 if len(t) <= 34 else 66
    return BASE + f"body{{width:1200px;height:630px}}</style><body><svg style='position:absolute;inset:0' width='1200' height='630'><path d='M0 612 1200 470V630H0z' fill='{L}'/></svg>{logo(56, 40, 128)}<div style='position:absolute;left:206px;top:84px;font-size:32px;line-height:1.2'>Эвакуатор <span style='color:{L}'>Даур</span></div><div style='position:absolute;left:58px;top:204px;width:1084px;font-size:{fs}px;line-height:1.08'>{nb(t)}</div></body>"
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
