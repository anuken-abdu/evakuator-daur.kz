# -*- coding: utf-8 -*-
"""Генератор сайта «Эвакуатор Даур»: python3 src/build.py → dist/"""
import html, re, json, pathlib, shutil, datetime, hashlib, urllib.parse
from data import *

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
VER = datetime.datetime.now().strftime("%y%m%d%H%M")
TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)
INDEXNOW_KEY = "dr" + hashlib.md5(SITE.encode()).hexdigest()[:26]
WA_URL = lambda t=WA_TEXT: f"https://wa.me/{WA}?text=" + urllib.parse.quote(t)
ALL_SVC = [("evakuator", s) for s in EVAK] + [("manipulyator", s) for s in MANIP]
URL_OF = lambda hub, s: f"/{hub}/{s['slug']}/"

P = {
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "chev": '<path d="M6 9l6 6 6-6"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "back": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "head": '<path d="M4 13v-1a8 8 0 0 1 16 0v1"/><path d="M4 13a2 2 0 0 1 2-2h1v6H6a2 2 0 0 1-2-2zM20 13a2 2 0 0 0-2-2h-1v6h1a2 2 0 0 0 2-2z"/><path d="M18 17c0 2-2 3-5 3h-1"/>',
    "send": '<path d="M4 12l16-8-6 16-3-7z"/>',
}
WA_PATH = "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"
def ic(n, cls="i"):
    if n == "wa": return f'<svg class="{cls} i-wa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="{WA_PATH}"/></svg>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{P[n]}</g></svg>'


# ---------- логотип: буква Д из имени компании на синей плитке ----------
MARK = '<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false"><rect width="64" height="64" rx="16" fill="#0a3fe0"/><path fill="#fff" fill-rule="evenodd" d="M23 13h23v27.5h5V53h-9v-5H22v5h-9V40.500h3.300C20.500 35 22.500 27 23 13zm8 8c-.6 9-2.200 15-4.900 19.500H37V21z"/></svg>'
def logo(cls=""):
    return f'<a class="logo {cls}" href="/" aria-label="{BRAND} — на главную">{MARK}<span>Эвакуатор <b>Даур</b></span></a>'
SCENE = json.loads((ROOT / "src/scene.json").read_text()); KARTA = json.loads((ROOT / "src/karta.json").read_text())
def img3(n, ws, alt, sizes, wh, cls="", eager=False):
    src = ", ".join(f"/assets/img/3d/{n}-{w}.webp?v={VER} {w}w" for w in ws)
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="/assets/img/3d/{n}-{ws[min(1, len(ws)-1)]}.webp?v={VER}" srcset="{src}" sizes="{sizes}" width="{wh[0]}" height="{wh[1]}" alt="{E(alt)}" {"" if eager is None else 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'}>'

NAV = [("/evakuator/", "Эвакуатор"), ("/manipulyator/", "Манипулятор"), ("/2v1/", "2 в 1"), ("/mezhgorod/", "Межгород"), ("/rajony/", "Районы"), ("/voprosy/", "Вопросы"), ("/kontakty/", "Контакты")]
NB = lambda t: re.sub(r"(?<![А-Яа-я0-9])([А-Яа-я0-9]{1,3}) ", "\\1\u00a0", t).replace(" —", "\u00a0—")

def tel(cls="btn btn-b", label=True):
    return f'<a class="{cls}" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>{PHONE_LOCAL}</span></a>'
def wa(text="Написать в WhatsApp", cls="btn btn-w", extra="", msg=WA_TEXT):
    return f'<a class="{cls}" {extra} href="{WA_URL(msg)}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>{text}</span></a>'
def geo_btn(cls="lnk"):
    return f'<button class="{cls}" type="button" data-geo><span>Отправить мою геолокацию</span>{ic("arrow")}</button>'
def cta(): return f'<div class="cta">{tel()}{wa()}</div>'

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=page" if h == cur else ""}>{n}</a></li>' for h, n in NAV)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
<header class="hdr"><div class="wrap hdr-in">{logo()}
<nav class="nav" id="nav" aria-label="Основное меню"><ul>{items}</ul></nav>
{tel("hdr-ph")}
<button class="burger" type="button" aria-label="Меню" aria-controls="nav" aria-expanded="false">{ic("menu", "i i-o")}{ic("close", "i i-c")}</button></div></header>'''

def footer():
    e = "".join(f'<li><a href="{URL_OF("evakuator", s)}">{s["short"]}</a></li>' for s in EVAK)
    m = "".join(f'<li><a href="{URL_OF("manipulyator", s)}">{s["short"]}</a></li>' for s in MANIP) + '<li><a href="/2v1/">Эвакуатор-манипулятор 2 в 1</a></li>'
    return f'''<footer class="ftr"><div class="wrap">
<div class="ftr-g"><div class="ftr-a">{logo()}<p>{HOURS + ". " if HOURS else ""}{CITY}, Жамбылская область и весь Казахстан.</p></div>
<div><h4>Эвакуатор</h4><ul>{e}</ul></div><div><h4>Манипулятор</h4><ul>{m}</ul></div>
<div><h4>Сайт</h4><ul><li><a href="/mezhgorod/">Межгород</a></li><li><a href="/rajony/">Районы и область</a></li><li><a href="/sovety/">Советы водителям</a></li><li><a href="/voprosy/">Вопросы</a></li><li><a href="/kontakty/">Контакты</a></li><li><a href="/prilozhenie/" data-install>Скачать приложение</a></li></ul></div></div>
<div class="ftr-b"><span>© {datetime.date.today().year} {BRAND}</span><a href="/politika/">Политика конфиденциальности</a><a href="{DEV_URL}" target="_blank" rel="noopener">Разработка и продвижение сайта {DEV_NAME}</a></div></div></footer>
<div class="fl" aria-label="Навигация по странице"><button class="fl-b fl-back" type="button" aria-label="Назад" hidden>{ic("back")}</button><button class="fl-b fl-top" type="button" aria-label="Наверх" hidden>{ic("up")}</button></div>
<div class="fab"><a class="fab-b fab-wa" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa" aria-label="Написать в WhatsApp">{ic("wa")}<span>WhatsApp</span></a><a class="fab-b fab-tel" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>Позвонить</span></a><button class="fab-b fl-chat" type="button" aria-label="Онлайн-диспетчер: задать вопрос" aria-controls="chat" aria-expanded="false">{ic("head")}<span>Диспетчер</span></button></div>
<section class="chat" id="chat" role="dialog" aria-label="Онлайн-диспетчер" hidden><div class="chat-h"><span class="chat-av">{ic("head")}</span><b>Онлайн-диспетчер</b><small>Подскажет по вызову и по грузу</small><button class="chat-x" type="button" aria-label="Закрыть чат">{ic("close")}</button></div>
<div class="chat-b" id="chatB" aria-live="polite"></div><div class="chat-q" id="chatQ"></div>
<form class="chat-f" id="chatF" autocomplete="off"><label class="sr" for="chatI">Ваш вопрос</label><input id="chatI" type="text" maxlength="500" placeholder="Что случилось и где вы?"><button type="submit" aria-label="Отправить">{ic("send")}</button></form></section>'''

AREA = [{"@type": "City", "name": CITY}, {"@type": "AdministrativeArea", "name": "Жамбылская область"}] + [{"@type": "Place", "name": s} for s in SUBURBS] + [{"@type": "Country", "name": "Казахстан"}]
ORG = {"@context": "https://schema.org", "@type": ["AutomotiveBusiness", "LocalBusiness"], "@id": SITE + "/#org", "name": BRAND,
       "url": SITE + "/", "telephone": PHONE, "image": SITE + "/assets/img/og/home.jpg", "logo": SITE + "/icon-512.png",
       "description": LEAD, "priceRange": "по запросу", "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": "Жамбылская область", "addressCountry": "KZ"},
       "geo": {"@type": "GeoCoordinates", "latitude": 42.9, "longitude": 71.37}, "areaServed": AREA,
       "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "customer service", "availableLanguage": ["ru", "kk"]},
       "knowsAbout": ["Эвакуатор", "Манипулятор", "Эвакуатор-манипулятор", "Эвакуация автомобиля после ДТП", "Перевозка автомобилей", "Доставка стройматериалов краном"],
       "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Услуги", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": SITE + URL_OF(h, s)}} for h, s in ALL_SVC]},
       "sameAs": [f"https://wa.me/{WA}"]}
if WORK_24:
    ORG["openingHoursSpecification"] = {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}

def ld_crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (h, n) in enumerate(items)]}
def ld_faq(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
def ld_svc(name, desc, url, stype, area=None):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc, "serviceType": stype,
            "provider": {"@id": SITE + "/#org"}, "url": SITE + url, "areaServed": area or AREA}

OG = {}
PAGE_NAMES = {"/evakuator/": "эвакуатор", "/manipulyator/": "манипулятор", "/2v1/": "2 в 1", "/mezhgorod/": "межгород", "/rajony/": "районы и область", "/voprosy/": "вопросы", "/kontakty/": "контакты", "/prilozhenie/": "приложение", "/sovety/": "советы",
              **{URL_OF(h, s): s["short"].lower() for h, s in ALL_SVC}, **{f"/mezhgorod/taraz-{r[0]}/": f"Тараз — {r[1]}" for r in ROUTES}}

def page(url, title, desc, body, cur="", ld=(), crumbs=None, og=None, og_title=None):
    og = og or ("home" if url == "/" else url.strip("/").replace("/", "-"))
    if url not in ("/404/", "/offline/"): OG[url] = (og, og_title or title.split(" — ")[0])
    lds = [ORG] + list(ld)
    if crumbs: lds.append(ld_crumbs([("/", "Главная")] + crumbs))
    if url == "/": lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "ru"})
    gtm = (f'<script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());</script>') if GTM_ID else \
          (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GADS_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GADS_ID}");</script>' if GADS_ID else "")
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Хлебные крошки"><ol><li><a href="/">Главная</a></li>' + "".join(
            f'<li><a href="{h}">{n}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{n}</li>' for i, (h, n) in enumerate(crumbs)) + "</ol></nav>"
    body = body.replace("<!--CRUMBS-->", cr)
    cfg = json.dumps({"api": API, "ads": [GADS_ID, GADS_CALL_LABEL, GADS_WA_LABEL], "tel": TEL, "phone": PHONE_LOCAL, "wa": WA, "h24": WORK_24, "names": PAGE_NAMES}, ensure_ascii=False)
    full = SITE + url
    return f'''<!doctype html>
<html lang="ru"><head>{gtm}
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#f1f3f9"><meta name="geo.region" content="{GEO_REGION}"><meta name="geo.placename" content="{CITY}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_KZ"><meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{full}">
<meta property="og:image" content="{SITE}/assets/img/og/{og}.jpg?v={VER}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{BRAND}"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preload" href="/assets/fonts/mf-cyrillic-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/mf-cyrillic-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={VER}">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)}
</head><body>
{header(cur)}
<main id="main">
{body}
</main>
{footer()}
<script>window.DR={cfg};window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script defer src="/_vercel/insights/script.js"></script><script src="/assets/app.js?v={VER}" defer></script>
</body></html>'''

def write(url, content):
    p = DIST / "404.html" if url == "/404/" else (DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")

# ---------- блоки ----------
def sec(title, inner, sub="", cls="", link=None, hid=""):
    lk = f'<a class="lnk" href="{link[1]}"><span>{link[0]}</span>{ic("arrow")}</a>' if link else ""
    return f'''<section class="sec {cls}"{f' id="{hid}"' if hid else ""}><div class="wrap"><div class="sec-h"><h2>{NB(title)}</h2>{f"<p>{sub}</p>" if sub else ""}{lk}</div>{inner}</div></section>'''

def rows(items, hub, exclude=None):
    """Услуги строками во всю ширину: крупное название, пояснение, стрелка."""
    return '<ul class="rw">' + "".join(f'<li><a href="{URL_OF(hub, s)}"><b>{NB(s["short"])}</b><span>{s["text"]}</span>{ic("arrow")}</a></li>' for s in items if s["slug"] != exclude) + "</ul>"
def links(li): return '<ul class="rw rw-s">' + "".join(f'<li><a href="{u}"><b>{NB(t)}</b><span>{d}</span>{ic("arrow")}</a></li>' for u, t, d in li) + "</ul>"

W3, H3 = SCENE["size"]
ALT = {"evak": "Эвакуатор везёт белый автомобиль на платформе, кран сложен", "manip": "Кран манипулятора ставит поддон с блоками на платформу"}
def shot(k, sizes, cls="", eager=False): return img3("daur-" + k, SCENE["daur-" + k], ALT[k], sizes, (W3, H3), cls, eager)

def hero():
    """Первый экран: слово во всю ширину, машина стоит поверх букв. Переключатель показывает ту же машину в двух работах."""
    im = "".join(shot(m["key"], "(min-width: 1141px) 72vw, 118vw", "hs-c" if i else "hs-c on", i == 0).replace("<img", f'<img data-c="{m["key"]}"', 1) for i, m in enumerate(MODES))
    b = "".join(f'<button type="button" data-k="{m["key"]}" data-wa="{m["wa"]}" aria-pressed="{"false" if i else "true"}">{m["short"]}</button>' for i, m in enumerate(MODES))
    t = "".join(f'<div data-p="{m["key"]}"{" hidden" if i else ""}><b>{m["name"]}</b><p>{m["text"]}</p></div>' for i, m in enumerate(MODES))
    return f'''<section class="hero"><div class="wrap">
<h1><span class="h1-a">Эвакуатор</span> <span class="h1-b">в&nbsp;Таразе и&nbsp;манипулятор в&nbsp;одной машине</span></h1>
<div class="hs" style="--asp:{W3}/{H3}">{im}</div>
<div class="hb"><div class="hb-l"><div class="md" role="group" aria-label="Что нужно">{b}</div><div class="md-t" aria-live="polite">{t}</div></div>
<div class="hb-r">{tel("big")}<div class="hb-w">{wa("Написать в WhatsApp", "btn btn-w", "data-send")}{geo_btn("btn btn-l")}</div><p class="geo-s" data-geo-s aria-live="polite"></p></div></div>
</div></section>'''

def two(link=True):
    li = "".join(f"<li><b>{NB(t)}</b><p>{d}</p></li>" for t, d in TWO)
    pics = f'<div class="tw-p"><figure>{shot("evak", "(min-width: 768px) 46vw, 92vw")}<figcaption>Едет как эвакуатор</figcaption></figure><figure>{shot("manip", "(min-width: 768px) 46vw, 92vw")}<figcaption>Работает как манипулятор</figcaption></figure></div>'
    return sec("Почему 2 в 1 удобнее", pics + f'<ul class="tw">{li}</ul>', "Одна машина с платформой и краном. Там, где обычный эвакуатор вызывает второй кран, мы справляемся сами.", "sec-l", ("Подробнее о машине", "/2v1/") if link else None)

def steps(L=STEPS): return '<ol class="stp">' + "".join(f"<li><b>{t}</b><p>{d}</p></li>" for t, d in L) + "</ol>"
MP = {"karaganda": "", "astana": "", "pavlodar": "", "ust-kamenogorsk": "mb", "balkhash": "", "almaty": "", "zhezkazgan": "ml", "shymkent": "mb", "kokshetau": "", "petropavlovsk": "", "kostanay": "ml", "aktobe": "mt", "uralsk": "mt", "atyrau": "ml", "aktau": "ml", "kyzylorda": "ml", "turkestan": "ml", "taldykorgan": "", "semey": "mt"}
def routes(exclude=None, cls=""):
    return f'<ul class="rt{cls}">' + "".join(f'<li><a href="/mezhgorod/taraz-{r[0]}/">{r[1]}{ic("arrow")}</a></li>' for r in ROUTES if r[0] != exclude) + "</ul>"
def karta():
    p = KARTA["pos"]
    a = "".join(f'<a class="{MP[r[0]]}" href="/mezhgorod/taraz-{r[0]}/" style="--x:{p[r[0]][0]}%;--y:{p[r[0]][1]}%">{r[1]}</a>' for r in ROUTES)
    im = img3("karta", SCENE["karta"], "Карта Казахстана с дорогами из Тараза во все крупные города", "(min-width: 1800px) 1700px, 94vw", (2000, round(2000 / KARTA["asp"])))
    return f'<div class="mp" style="--asp:{KARTA["asp"]}">{im}<b style="--x:{p["taraz"][0]}%;--y:{p["taraz"][1]}%">Тараз</b>{a}</div>' + routes(None, " rt-m")
MEZH_SUB = "Перевозим автомобили и грузы из Тараза и обратно. На карте крупные города, в остальные тоже поедем."
def mezh(link=True): return sec("Межгород по всему Казахстану", karta(), MEZH_SUB, "sec-b", ("Подробнее о межгороде", "/mezhgorod/") if link else None)

def areas():
    t = ", ".join(f'<a href="/rajony/{x["slug"]}/">{x["name"]}</a>' for x in TOWNS)
    return f'<div class="ar"><div><h3>Микрорайоны и массивы Тараза</h3><p>{", ".join(AREAS)} и весь город</p></div><div><h3>Жамбылская область</h3><p>{t}, {", ".join(VILLAGES)}</p></div></div>'
def call_info(L=CALL_INFO): return '<dl class="ci">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in L) + "</dl>"
def faq_html(faq): return '<div class="faq">' + "".join(f'<details{" open" if i == 0 else ""}><summary>{q}{ic("chev")}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(faq)) + "</div>"
def ck(items): return '<ul class="ck">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"
def band(title="Нужна машина?", sub="Скажите, где вы и что везём. Назовём цену до выезда."):
    return f'''<section class="band"><div class="wrap"><h2>{title}</h2><p>{sub}</p>{tel("big")}<div class="hb-w">{wa()}{geo_btn("btn btn-l")}</div><p class="geo-s" data-geo-s aria-live="polite"></p></div></section>'''
def ph(h1, lead, k=None):
    pic = f'<div class="ph-pic">{shot(k, "(min-width: 1141px) 50vw, 94vw", "", True)}</div>' if k else ""
    return f'''<section class="ph{" ph-i" if k else ""}"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>{NB(h1)}</h1><p class="lead">{lead}</p>{cta()}</div>{pic}</div></section>'''

# ---------- страницы ----------
def build_home():
    body = f"""{hero()}
{sec("Эвакуатор", rows(EVAK, "evakuator"), "Автомобиль едет на платформе, а не на тросе.", "", ("Всё об эвакуаторе", "/evakuator/"))}
{two()}
{sec("Манипулятор", rows(MANIP, "manipulyator"), "Кран поднимет, платформа довезёт.", "", ("Всё о манипуляторе", "/manipulyator/"))}
{mezh()}
{sec("Как вызвать", steps(), "", "")}
{sec("Что сказать при звонке", call_info(), "Так быстрее найдём вас и назовём цену.", "sp sec-w")}
{sec("Где работаем", areas(), "", "sec-l", ("Районы и область", "/rajony/"))}
{sec("Вопросы", faq_html(FAQ[:6]), "", "sp", ("Все вопросы", "/voprosy/"))}
{band()}"""
    write("/", page("/", f"Эвакуатор в Таразе и манипулятор 2 в 1, межгород — {BRAND}", f"Эвакуатор и манипулятор в Таразе в одной машине. Перевозим автомобили на платформе, поднимаем грузы краном. По области и всему Казахстану. Тел. {PHONE_LOCAL}.", body, "/", [ld_faq(FAQ[:6])], og_title="Эвакуатор и манипулятор в Таразе"))

def build_hubs():
    for hub, items, h1, lead, k, title, desc, st, other, oh, on in (
        ("evakuator", EVAK, "Эвакуатор в Таразе", "Перевозим легковые автомобили, внедорожники, микроавтобусы и технику на платформе. По городу, области и всему Казахстану.", "evak",
         f"Эвакуатор в Таразе: вызов по городу, области и межгород — {BRAND}", f"Услуги эвакуатора в Таразе: легковые, внедорожники, после ДТП, поломка на трассе. Цена до выезда. Тел. {PHONE_LOCAL}.", "Эвакуатор", MANIP, "manipulyator", "Манипулятор"),
        ("manipulyator", MANIP, "Манипулятор в Таразе", "Поднимаем, везём и ставим на место: стройматериалы, бытовки, станки и оборудование. Погрузчик и грузчики не нужны.", "manip",
         f"Услуги манипулятора в Таразе: погрузка и доставка — {BRAND}", f"Манипулятор в Таразе: стройматериалы, бытовки, оборудование, погрузка и разгрузка краном. По области и межгород. Тел. {PHONE_LOCAL}.", "Манипулятор", EVAK, "evakuator", "Эвакуатор")):
        url = f"/{hub}/"; HOW, ST, CI, CS, FQ = ("Как вызвать", STEPS, CALL_INFO, "Так быстрее найдём вас и назовём цену.", FAQ) if hub == "evakuator" else ("Как заказать", STEPS_M, CALL_INFO_M, "Так сразу подберём машину и назовём цену.", FAQ_M)
        body = f"""{ph(h1, lead, k)}{sec("Что перевозим" if hub == "evakuator" else "Что делаем", rows(items, hub))}{sec(HOW, steps(ST), "", "sec-l")}{sec("Что сказать при звонке", call_info(CI), CS, "sp")}{two()}{sec("Вопросы", faq_html(FQ), "", "sp")}{sec(on, rows(other, oh), "Та же машина, вторая работа.", "sec-w")}{band()}"""
        write(url, page(url, title, desc, body, url, [ld_svc(h1, lead, url, st), ld_faq(FQ)], crumbs=[(url, st)], og_title=h1))
    for hub, s in ALL_SVC:
        HOW, ST, CI, CS, FQ = ("Как вызвать", STEPS, CALL_INFO, "Так быстрее найдём вас и назовём цену.", FAQ) if hub == "evakuator" else ("Как заказать", STEPS_M, CALL_INFO_M, "Так сразу подберём машину и назовём цену.", FAQ_M)
        url = URL_OF(hub, s); k = "evak" if hub == "evakuator" else "manip"; items = EVAK if hub == "evakuator" else MANIP; st = "Эвакуатор" if hub == "evakuator" else "Манипулятор"
        fq = s["faq"] + [q for q in FQ[1:5] if q[0] not in [x[0] for x in s["faq"]]][:3]
        body = f"""{ph(s["name"], s["text"], k)}{sec("Что делаем", ck(s["points"]), "", "sp")}{sec(HOW, steps(ST), "", "sec-l")}{sec("Что сказать при звонке", call_info(CI), CS, "sp")}{sec("Вопросы", faq_html(fq), "", "sp sec-w")}{sec("Другие услуги", rows(items, hub, s["slug"]), "", "sec-l")}{band()}"""
        write(url, page(url, f'{s["name"]} — {BRAND}', f'{s["text"]} Тел. {PHONE_LOCAL}.', body, f"/{hub}/", [ld_svc(s["name"], s["text"], url, st), ld_faq(fq)], crumbs=[(f"/{hub}/", st), (url, s["short"])], og_title=s["short"]))

def build_two():
    h1 = "Эвакуатор-манипулятор 2 в 1 в Таразе"; lead = "Грузовик с ровной платформой и краном. Везёт автомобиль, поднимает груз, достаёт машину из кювета."
    fq = FAQ[2:3] + FAQ[5:6] + [("Когда нужен именно эвакуатор-манипулятор?", "Когда автомобиль не катится, лежит в кювете или стоит вплотную к другим машинам. А ещё когда нужно привезти тяжёлый груз и сразу его снять."), ("Это дороже обычного эвакуатора?", "Цена зависит от задачи. Если машина на ходу и нужна только платформа, считаем как обычную эвакуацию. Если нужен кран, скажем об этом и назовём сумму до выезда.")] + FAQ[1:2]
    body = f"""{ph(h1, lead, "manip")}{two(False)}{sec("Эвакуатор", rows(EVAK, "evakuator"))}{sec("Манипулятор", rows(MANIP, "manipulyator"), "", "sec-w")}{sec("Вопросы", faq_html(fq), "", "sp sec-l")}{band()}"""
    write("/2v1/", page("/2v1/", f"Эвакуатор-манипулятор 2 в 1 в Таразе — {BRAND}", f"{lead} Тараз, Жамбылская область, межгород. Тел. {PHONE_LOCAL}.", body, "/2v1/", [ld_svc(h1, lead, "/2v1/", "Эвакуатор-манипулятор"), ld_faq(fq)], crumbs=[("/2v1/", "2 в 1")], og_title="Эвакуатор-манипулятор 2 в 1"))

def build_mezhgorod():
    h1 = "Эвакуатор и манипулятор из Тараза по Казахстану"; lead = MEZH["text"] + " Дату, адреса и цену согласуем заранее."
    fq = [("Как рассчитать стоимость межгорода?", "Цена зависит от расстояния, автомобиля или веса груза и от того, есть ли попутный рейс. Назовите оба города, посчитаем до выезда."), ("Можно отправить машину без водителя?", "Да. Договоримся, кто передаст ключи и документы и кто встретит автомобиль на месте."), ("Везёте автомобиль, который не на ходу?", "Да, погрузим лебёдкой или краном.")] + FAQ[4:5]
    body = f"""{ph(h1, lead, "evak")}{mezh(False)}{sec("Что возим", ck(["Автомобили на ходу и без хода, после покупки или аварии", "Мототехнику, мини-технику и прицепы", "Станки, оборудование и стройматериалы на поддонах", "Обратный рейс в Тараз из любого города"]), "", "sp")}{sec("Как заказать", steps(), "", "sec-l")}{sec("Вопросы", faq_html(fq), "", "sp")}{band("Нужно в другой город?")}"""
    write("/mezhgorod/", page("/mezhgorod/", f"Межгород из Тараза: эвакуатор и манипулятор по Казахстану — {BRAND}", f"{lead} Алматы, Шымкент, Астана, Караганда и другие города. Тел. {PHONE_LOCAL}.", body, "/mezhgorod/", [ld_svc(h1, lead, "/mezhgorod/", "Перевозка автомобилей и грузов"), ld_faq(fq)], crumbs=[("/mezhgorod/", "Межгород")], og_title="Межгород по Казахстану"))
    for sl, n, to, fr, via in ROUTES:
        url = f"/mezhgorod/taraz-{sl}/"; h1 = f"Эвакуатор Тараз — {n}"
        lead = f"Перевозим автомобили и грузы из Тараза {to} и {fr} в Тараз. На платформе, с погрузкой краном."
        fq = [(f"Сколько стоит эвакуатор из Тараза {to}?", "Зависит от автомобиля или веса груза, точных адресов и попутной загрузки. Назовём сумму до выезда."), (f"Забираете машины {fr} в Тараз?", "Да, в обратную сторону тоже возим. Дату согласуем при заказе.")] + ([("Каким путём едете?", f"Обычно через {via}. Точный маршрут зависит от погоды, дороги и попутных адресов.")] if via else []) + [("Машина не на ходу, возьмёте?", "Да, погрузим лебёдкой или краном и закрепим на платформе.")]
        body = f"""{ph(h1, lead, "evak")}{sec("Что возим по маршруту", ck([f"Автомобили из Тараза {to}: на ходу, после ДТП и поломки", "Машины, купленные в другом городе, с доставкой к дому", "Стройматериалы, станки и оборудование с разгрузкой краном", "Мототехнику, прицепы и мини-технику"]), "", "sp")}{sec("Как заказать", steps(), "", "sec-l")}{sec("Вопросы", faq_html(fq), "", "sp")}{sec("Другие направления", routes(sl), "", "sec-w")}{band()}"""
        write(url, page(url, f"{h1}: перевозка авто и грузов", f"{lead} Тел. {PHONE_LOCAL}.", body, "/mezhgorod/", [ld_svc(h1, lead, url, "Перевозка автомобилей и грузов"), ld_faq(fq)], crumbs=[("/mezhgorod/", "Межгород"), (url, f"Тараз — {n}")], og_title=h1))

def build_areas():
    h1 = "Эвакуатор по районам Тараза и области"; lead = "Приезжаем во все микрорайоны Тараза, в города, посёлки и на трассы Жамбылской области."
    body = f"""{ph(h1, lead)}{sec("Где работаем", areas())}{sec("Города и посёлки", links([(f'/rajony/{t["slug"]}/', t["name"], t["text"]) for t in TOWNS]), "", "sec-l")}{sec("Что сказать при звонке", call_info(), "", "sp")}{band()}"""
    write("/rajony/", page("/rajony/", f"Эвакуатор и манипулятор: районы Тараза, Жамбылская область — {BRAND}", f"{lead} {', '.join(SUBURBS)}. Тел. {PHONE_LOCAL}.", body, "/rajony/", crumbs=[("/rajony/", "Районы")], og_title="Районы Тараза и область"))
    for t in TOWNS:
        url = f'/rajony/{t["slug"]}/'; h1 = f'Эвакуатор и манипулятор {t["in"]}'
        fq = [(f'Приедете {t["to"]} из Тараза?', "Да. Назовите адрес или километр трассы, скажем стоимость и время до выезда."), ("Куда можно отвезти машину?", "В Тараз, в местный автосервис, домой или в другой город Казахстана. Адрес выбираете вы.")] + FAQ[1:3]
        rest = [(f'/rajony/{o["slug"]}/', o["name"], o["text"]) for o in TOWNS if o is not t]
        body = f"""{ph(h1, t["text"], "evak")}{sec("Эвакуатор", rows(EVAK, "evakuator"))}{sec("Манипулятор", rows(MANIP, "manipulyator"), "", "sec-l")}{sec("Вопросы", faq_html(fq), "", "sp")}{sec("Рядом", links(rest), "", "sec-w")}{band()}"""
        write(url, page(url, f"{h1} — {BRAND}", f'{t["text"]} Тел. {PHONE_LOCAL}.', body, "/rajony/", [ld_svc(h1, t["text"], url, "Эвакуатор и манипулятор", t["name"]), ld_faq(fq)], crumbs=[("/rajony/", "Районы"), (url, t["name"])], og_title=h1))

def build_guides():
    lead = "Коротко о том, что делать на дороге и как подготовить груз."
    L = lambda skip=None: links([(f'/sovety/{a["slug"]}/', a["title"], a["desc"]) for a in GUIDES if a is not skip])
    write("/sovety/", page("/sovety/", f"Советы водителям: ДТП, буксировка, манипулятор — {BRAND}", "Что делать после ДТП, можно ли буксировать автомат, как подготовить груз и площадку для манипулятора.", f'{ph("Советы водителям", lead)}{sec("Статьи", L())}{band()}', "/sovety/", crumbs=[("/sovety/", "Советы")], og_title="Советы водителям"))
    for a in GUIDES:
        url = f'/sovety/{a["slug"]}/'; txt = "".join(f"<h2>{h}</h2>" + "".join(f"<p>{x}</p>" for x in ps) for h, ps in a["body"])
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "inLanguage": "ru", "datePublished": "2026-12-28", "dateModified": TODAY, "mainEntityOfPage": SITE + url, "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"}, "image": SITE + "/assets/img/og/home.jpg"}
        body = f'''{ph(a["title"], a["desc"])}<section class="sec"><div class="wrap"><div class="prose">{txt}</div></div></section>{sec("Вопросы", faq_html(a["faq"]), "", "sp sec-l")}{sec("Читайте также", L(a))}{band()}'''
        write(url, page(url, f'{a["title"]} — {BRAND}', a["desc"], body, "/sovety/", [ld, ld_faq(a["faq"])], crumbs=[("/sovety/", "Советы"), (url, a["short"])], og_title=a["title"]))

def build_misc():
    allq = FAQ + CARS_EXTRA
    body = f"""{ph("Вопросы и ответы", "Вызов, цена, межгород, кран и работа с компаниями.")}{sec("Частые вопросы", faq_html(allq), "", "sp")}{sec("Что сказать при звонке", call_info(), "", "sp sec-w")}{band()}"""
    write("/voprosy/", page("/voprosy/", f"Вопросы об эвакуаторе и манипуляторе в Таразе — {BRAND}", "Как вызвать эвакуатор в Таразе, от чего зависит цена, какие грузы поднимает кран, как работаем по трассе и на межгороде. Ответы и телефон.", body, "/voprosy/", [ld_faq(allq)], crumbs=[("/voprosy/", "Вопросы")], og_title="Вопросы и ответы"))
    ct = f"""<dl class="ci ci-c"><div><dt>Телефон</dt><dd><a href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a></dd></div>
<div><dt>WhatsApp</dt><dd><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{PHONE_LOCAL}</a></dd></div>
{f'<div><dt>Режим работы</dt><dd>{HOURS}</dd></div>' if HOURS else ""}<div><dt>Где работаем</dt><dd>{CITY}, Жамбылская область и весь Казахстан</dd></div></dl>"""
    body = f"""{ph("Контакты", "Звоните или пишите в WhatsApp. Геолокация и фото помогут приехать быстрее.")}{sec("Связь", ct, "", "sp")}{sec("Что сказать при звонке", call_info(), "", "sp sec-l")}{band()}"""
    write("/kontakty/", page("/kontakty/", f"Контакты {BRAND}: {PHONE_LOCAL}, Тараз", f"{BRAND}: телефон и WhatsApp {PHONE_LOCAL}. Эвакуатор и манипулятор в Таразе и по Казахстану.", body, "/kontakty/", crumbs=[("/kontakty/", "Контакты")], og_title="Контакты"))
    S = [("Какие данные мы получаем", "Сайт не собирает персональные данные через формы. Геолокацию берём только по вашему нажатию и сразу вставляем в сообщение WhatsApp, на сервер она не отправляется. Если вы звоните или пишете в WhatsApp, мы видим номер телефона и ваши сообщения."),
         ("Зачем", "Чтобы связаться с вами, уточнить детали и выполнить заказ."),
         ("Аналитика", "Сайт может использовать сервисы веб-аналитики, которые собирают обезличенные данные о посещениях и нажатиях."),
         ("Передача третьим лицам", "Мы не передаём ваши данные третьим лицам, кроме случаев, предусмотренных законодательством Республики Казахстан."),
         ("Обращения", f"По вопросам обработки данных звоните или пишите: {PHONE_LOCAL}.")]
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>Политика конфиденциальности</h1><p class="lead">Как сайт {DOMAIN} обрабатывает данные посетителей.</p></div></div></section>
<section class="sec"><div class="wrap prose">{"".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in S)}</div></section>"""
    write("/politika/", page("/politika/", f"Политика конфиденциальности — {BRAND}", f"Политика обработки данных посетителей сайта {DOMAIN}.", body, crumbs=[("/politika/", "Политика конфиденциальности")], og_title="Политика конфиденциальности"))
    inst = [("Android", "Нажмите «Установить приложение» и подтвердите. Если кнопка не сработала, откройте меню Chrome и выберите «Установить приложение» или «Добавить на главный экран»."),
            ("iPhone", "Откройте сайт в Safari, нажмите «Поделиться» внизу экрана, выберите «На экран Домой» и «Добавить»."),
            ("Компьютер", "В Chrome или Edge нажмите значок установки справа в адресной строке или выберите в меню «Установить».")]
    body = f"""<section class="ph"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>Приложение «{BRAND}»</h1><p class="lead">Иконка на экране телефона: звонок диспетчеру, WhatsApp и геолокация в одно касание. Бесплатно, прямо с сайта, без Play Market и App Store.</p>
<p class="inst"><button class="btn btn-b" type="button" data-install><span>Установить приложение</span>{ic("arrow")}</button></p></div></div></section>
{sec("Как установить", '<dl class="ci">' + "".join(f'<div class="ins"><dt>{a}</dt><dd>{d}</dd></div>' for a, d in inst) + "</dl>", "", "sp")}
{sec("Что внутри", ck(["Звонок диспетчеру в одно касание", "Геолокация в WhatsApp, чтобы вас быстрее нашли", "WhatsApp для фото машины или груза", "Онлайн-диспетчер с ответами на вопросы", "Открывается с главной, просмотренные страницы доступны без интернета"]), "", "sp sec-l")}{band()}"""
    write("/prilozhenie/", page("/prilozhenie/", f"Приложение «{BRAND}» — эвакуатор и манипулятор {CITY_IN}", "Установите приложение на телефон: звонок, WhatsApp и геолокация в одно касание. Бесплатно, прямо с сайта.", body, crumbs=[("/prilozhenie/", "Приложение")], og_title="Приложение"))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><h1>Нет подключения к интернету</h1><p class="lead">Проверьте связь и обновите страницу. Позвонить можно и без интернета.</p>{cta()}</div></div></section>"""
    write("/offline/", page("/offline/", f"Нет связи — {BRAND}", "Нет подключения к интернету.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><h1>Страница не найдена</h1><p class="lead">Возможно, она переехала. Выберите услугу ниже или позвоните.</p>{cta()}</div></div></section>{sec("Услуги", rows(EVAK, "evakuator"))}"""
    write("/404/", page("/404/", f"Страница не найдена — {BRAND}", "Страница не найдена.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))

SW_JS = """const C = "dr-__VER__";
const CORE = ["/", "/offline/", "/assets/styles.css?v=__VER__", "/assets/app.js?v=__VER__"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(C).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/") || u.pathname.startsWith("/stats/")) return;
  if (r.mode === "navigate") {
    e.respondWith(fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r).then((m) => m || caches.match("/offline/"))));
    return;
  }
  if (u.pathname.startsWith("/assets/")) {
    e.respondWith(caches.match(r).then((m) => m || fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })));
  }
});
"""

def build_meta():
    urls = [u for u in OG if u != "/404/"]
    sm = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{'1.0' if u == '/' else '0.8'}</priority></url>\n" for u in urls)
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n', encoding="utf-8")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Bingbot", "YandexBot"]
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /stats/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    ll = [f"# {BRAND}", "", f"> {LEAD}", "", "## Главное", f"- Город: {CITY} (Казахстан), микрорайоны {', '.join(AREAS)}; область: {', '.join(SUBURBS + VILLAGES)}; межгород по всему Казахстану",
          f"- Телефон: {PHONE_LOCAL} ({PHONE}), WhatsApp: https://wa.me/{WA} (можно прислать геолокацию и фото)"] + ([f"- Режим работы: {HOURS}"] if HOURS else []) + [
          "- Машина: эвакуатор-манипулятор 2 в 1, ровная платформа и кран", "- Стоимость: зависит от расстояния, автомобиля или веса груза, состояния машины и работы крана; называют до выезда", "- Работают с частными лицами и компаниями"]
    for t, h, L in (("Эвакуатор", "evakuator", EVAK), ("Манипулятор", "manipulyator", MANIP)): ll += ["", f"## {t}"] + [f"- [{s['short']}]({SITE}{URL_OF(h, s)}): {s['text']}" for s in L]
    ll += ["", "## Когда нужен 2 в 1", f"Подробнее: {SITE}/2v1/"] + [f"- {t}. {d}" for t, d in TWO] + ["", "## Межгород"] + [f"- [Тараз — {r[1]}]({SITE}/mezhgorod/taraz-{r[0]}/)" for r in ROUTES] + ["", "## Область"] + [f"- [{t['name']}]({SITE}/rajony/{t['slug']}/): {t['text']}" for t in TOWNS]
    ll += ["", "## Как вызвать"] + [f"- {t}: {d}" for t, d in STEPS] + ["", "## Советы"] + [f"- [{a['title']}]({SITE}/sovety/{a['slug']}/): {a['desc']}" for a in GUIDES] + ["", "## Частые вопросы"] + [f"- {q} {a}" for q, a in FAQ + CARS_EXTRA]
    (DIST / "llms.txt").write_text("\n".join(ll) + "\n", encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({"id": "/", "name": f"{BRAND}, Тараз", "short_name": "Даур", "lang": "ru", "description": "Эвакуатор и манипулятор в Таразе: звонок, WhatsApp и геолокация в одно касание.",
        "start_url": "/?source=app", "scope": "/", "display": "standalone", "orientation": "portrait", "background_color": "#f1f3f9", "theme_color": "#f1f3f9", "categories": ["business", "utilities"],
        "icons": [{"src": f"/icon-192.png?v={VER}", "sizes": "192x192", "type": "image/png", "purpose": "any"}, {"src": f"/icon-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "any"}, {"src": f"/icon-maskable-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "shortcuts": [{"name": "Отправить геолокацию", "short_name": "Геолокация", "url": "/?do=geo"}, {"name": "Эвакуатор", "url": "/evakuator/"}, {"name": "Манипулятор", "url": "/manipulyator/"}, {"name": "Онлайн-диспетчер", "short_name": "Диспетчер", "url": "/?chat=1"}]}, ensure_ascii=False), encoding="utf-8")
    (DIST / "sw.js").write_text(SW_JS.replace("__VER__", VER), encoding="utf-8")
    (DIST / "stats").mkdir(parents=True, exist_ok=True); names = json.dumps({u: v[1] for u, v in OG.items()}, ensure_ascii=False)
    (DIST / "stats" / "index.html").write_text((ROOT / "src" / "stats.html").read_text(encoding="utf-8").replace("/*PAGES*/{}", names), encoding="utf-8")
    (ROOT / "src" / "og_list.json").write_text(json.dumps(OG, ensure_ascii=False, indent=1), encoding="utf-8")

def build_assets():
    shutil.copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True); shutil.copy(ROOT / "src" / "app.js", DIST / "assets" / "app.js")
    for f in ("favicon.ico", "favicon-32.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        if (ROOT / "assets" / f).exists(): shutil.copy(ROOT / "assets" / f, DIST / f)

if __name__ == "__main__":
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir(); build_assets(); build_home(); build_hubs(); build_two(); build_mezhgorod(); build_areas(); build_guides(); build_misc(); build_meta()
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8"); print("pages:", len(OG))
