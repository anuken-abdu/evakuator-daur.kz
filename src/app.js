/* Эвакуатор Даур: меню, «назад/наверх», онлайн-помощник, учёт звонков и WhatsApp в Google Ads */
(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var CFG = window.DR || {}, API = CFG.api || "", body = document.body;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- меню ---------- */
  var burger = $(".burger");
  function setNav(o) { body.classList.toggle("nav-open", o); if (burger) burger.setAttribute("aria-expanded", o ? "true" : "false"); }
  if (burger) burger.addEventListener("click", function () { setNav(!body.classList.contains("nav-open")); });
  $$(".nav a").forEach(function (a) { a.addEventListener("click", function () { setNav(false); }); });
  window.addEventListener("resize", function () { if (window.innerWidth > 1120) setNav(false); });

  /* ---------- конверсии ---------- */
  var ADS = CFG.ads || [], last = {};
  function conv(ev) {
    if (!window.gtag) return;
    var now = Date.now(); if (last[ev] && now - last[ev] < 1500) return; last[ev] = now;
    try {
      window.gtag("event", ev === "call" ? "phone_click" : "whatsapp_click", { transport_type: "beacon" });
      var label = ev === "call" ? ADS[1] : ADS[2];
      if (ADS[0] && label) window.gtag("event", "conversion", { send_to: ADS[0] + "/" + label, value: 1.0, currency: "USD", transport_type: "beacon" });
      // конверсия Google Ads по событию тега Google (ads_conversion_phone_call_lead)
      if (ev === "call") window.gtag("event", "ads_conversion_phone_call_lead", { transport_type: "beacon" });
    } catch (e) {}
  }
  /* ---------- отчёт о посетителях (Telegram) ---------- */
  var T0 = Date.now(), sent = {};
  var MDL = "", OV = "";
  // модель телефона Android (Chrome, Samsung Internet, Edge, Opera); iPhone определяется на сервере по размеру экрана
  try { if (navigator.userAgentData && navigator.userAgentData.getHighEntropyValues) navigator.userAgentData.getHighEntropyValues(["model", "platformVersion"]).then(function (v) { MDL = (v && v.model) || ""; OV = (v && v.platformVersion) || ""; }).catch(function () {}); } catch (e) {}
  function hit(t) {
    try {
      if (navigator.webdriver) return;
      var st = window.sessionStorage, ls = window.localStorage;
      if (t === "pv") { if (st.getItem("_dr")) return; st.setItem("_dr", "1"); ls.setItem("_drn", String((+ls.getItem("_drn") || 0) + 1)); }
      else { if (sent[t] && Date.now() - sent[t] < 60000) return; sent[t] = Date.now(); }
      var q = {}, u = new URLSearchParams(location.search);
      ["gclid", "gbraid", "wbraid", "utm_source", "utm_campaign", "source"].forEach(function (k) { var v = u.get(k); if (v) q[k] = v.slice(0, 80); });
      if (t === "pv") st.setItem("_drq", JSON.stringify({ q: q, r: document.referrer || "" }));
      var first = {}; try { first = JSON.parse(st.getItem("_drq") || "{}"); } catch (e) {}
      var data = JSON.stringify({ t: t, p: location.pathname, r: first.r || document.referrer || "", q: first.q || q, n: +ls.getItem("_drn") || 1, d: t === "pv" ? 0 : Math.round((Date.now() - T0) / 1000), m: MDL.slice(0, 60), ov: OV.slice(0, 12), sw: screen.width, sh: screen.height, dpr: window.devicePixelRatio || 1, tp: navigator.maxTouchPoints || 0 });
      if (navigator.sendBeacon) navigator.sendBeacon(API + "/api/hit/", new Blob([data], { type: "text/plain;charset=UTF-8" }));
      else fetch(API + "/api/hit/", { method: "POST", headers: { "content-type": "text/plain;charset=UTF-8" }, body: data, keepalive: true });
    } catch (e) {}
  }
  window.__hit = hit;
  // «новый посетитель» — только после действия живого человека: прокрутка, касание, клик, клавиша или движение мыши.
  // Роботы (проверки Google, превью ссылок) страницу только загружают, поэтому не попадают ни в Telegram, ни в статистику.
  (function () {
    var done = false, moves = 0, evs = ["scroll", "pointerdown", "touchstart", "keydown", "mousemove", "wheel"];
    function human(e) {
      if (done) return;
      if (e.type === "mousemove" && ++moves < 4) return;
      if (e.type === "scroll" && (window.scrollY || 0) < 30) return;
      if (Date.now() - T0 < 600) return;
      done = true; evs.forEach(function (n) { window.removeEventListener(n, human, true); });
      hit("pv");
    }
    evs.forEach(function (n) { window.addEventListener(n, human, { capture: true, passive: true }); });
  })();
  window.addEventListener("appinstalled", function () { hit("app"); });
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-ev]"); if (a) { conv(a.getAttribute("data-ev")); hit(a.getAttribute("data-ev")); }
  });

  /* ---------- назад / наверх ---------- */
  var bBack = $(".fl-back"), bTop = $(".fl-top");
  var inner = location.pathname !== "/";
  if (bBack) {
    bBack.hidden = !inner;
    bBack.addEventListener("click", function () {
      var same = false; try { same = document.referrer && new URL(document.referrer).host === location.host; } catch (e) {}
      if (same && history.length > 1) { history.back(); return; }
      var cr = $$(".crumbs a"); location.href = cr.length ? cr[cr.length - 1].getAttribute("href") : "/";
    });
  }
  if (bTop) bTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); });
  var tick = false;
  function onScroll() {
    tick = false;
    var y = window.pageYOffset || document.documentElement.scrollTop;
    if (bTop) bTop.hidden = y < 600;
    var end = y + window.innerHeight >= document.documentElement.scrollHeight - 160;
    body.classList.toggle("at-end", end && y > 300);
    body.classList.toggle("top", y < 260);
  }
  window.addEventListener("scroll", function () { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* приложение: установка с сайта */
  (function () {
    var all = function (q) { return Array.prototype.slice.call(document.querySelectorAll(q)); };
    var standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
    var deferred = null, ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
    var hide = function () { all("[data-install]").forEach(function (b) { (b.closest("li") || b).hidden = true; }); };
    if (standalone) hide();
    window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; });
    window.addEventListener("appinstalled", function () { deferred = null; hide(); });
    all("[data-install]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        if (deferred) { e.preventDefault(); deferred.prompt(); deferred.userChoice.then(function () { deferred = null; }); }
        else if (b.tagName === "BUTTON") {
          var t = all(".ins")[ios ? 1 : 0];
          if (t) { t.scrollIntoView({ behavior: "smooth", block: "center" }); t.classList.add("ins-on"); setTimeout(function () { t.classList.remove("ins-on"); }, 2200); }
        }
      });
    });
    if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost"))
      window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });
  })();

  /* ================= онлайн-помощник ================= */
  var chat = $("#chat"), fab = $(".fl-chat"), cb = $("#chatB"), cq = $("#chatQ"), cf = $("#chatF"), ci = $("#chatI");
  if (!chat) return;
  var hist = [], started = false, busy = false, apiOk = true;
    var PH = CFG.phone || "", H24 = !!CFG.h24;

  function openChat() {
    if (!chat.hidden) return;
    hit("chat");
    chat.hidden = false; body.classList.add("chat-open"); fab.setAttribute("aria-expanded", "true");
    try { if (!(history.state && history.state.chat)) history.pushState({ chat: 1 }, ""); } catch (e) {}
    if (!started) { started = true; say("Здравствуйте! Я онлайн-диспетчер. Что нужно: эвакуатор для машины или манипулятор для груза?", QUICK); }
    if (window.innerWidth > 767) setTimeout(function () { ci.focus(); }, 50);
  }
  function hideChat() { if (chat.hidden) return; chat.hidden = true; body.classList.remove("chat-open"); fab.setAttribute("aria-expanded", "false"); fab.focus(); }
  function closeChat() { if (chat.hidden) return; if (history.state && history.state.chat) history.back(); else hideChat(); }
  window.addEventListener("popstate", function () { if (!(history.state && history.state.chat)) hideChat(); });
  if (/[?&]chat=1/.test(location.search)) setTimeout(openChat, 300);
  fab.addEventListener("click", function () { chat.hidden ? openChat() : closeChat(); });
  $(".chat-x").addEventListener("click", closeChat);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { setNav(false); closeChat(); } });

  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function linkify(s) {
    return esc(s).replace(/(\/(?:evakuator|manipulyator|2v1|mezhgorod|rajony|sovety|voprosy|kontakty|prilozhenie)[a-z0-9\-\/]*)/g, function (u) { var n = (CFG.names || {})[u]; return '<a href="' + u + '">' + (n || u) + '</a>'; })
      .replace(/(8 777 530 71 09)/g, '<a href="tel:' + CFG.tel + '" data-ev="call">$1</a>');
  }
  function add(role, text) {
    var m = document.createElement("div"); m.className = "msg " + (role === "u" ? "msg-u" : "msg-b");
    m.innerHTML = role === "u" ? esc(text) : linkify(text);
    if (role !== "u" && hist.some(function (h) { return h.role === "user"; })) {
      $$(".msg-wa", cb).forEach(function (x) { x.remove(); });
      var a = document.createElement("a"); a.className = "msg-wa"; a.href = waHref(); a.target = "_blank"; a.rel = "noopener"; a.setAttribute("data-ev", "wa");
      a.textContent = "Продолжить в WhatsApp"; m.appendChild(a);
    }
    cb.appendChild(m); cb.scrollTop = cb.scrollHeight;
  }
  function dots() { var t = document.createElement("div"); t.className = "msg msg-b dots"; t.innerHTML = "<i></i><i></i><i></i>"; cb.appendChild(t); cb.scrollTop = cb.scrollHeight; return t; }
  function say(text, quick) {
    var t = dots();
    setTimeout(function () { t.remove(); add("b", text); hist.push({ role: "assistant", content: text }); setQuick(quick); }, Math.min(1300, 350 + text.length * 5));
  }
  var QUICK = ["Машина не заводится", "Эвакуатор после ДТП", "Нужен манипулятор", "В другой город", "Сколько стоит?"];
  function setQuick(list) {
    cq.innerHTML = "";
    (list || QUICK).forEach(function (q) { var b = document.createElement("button"); b.type = "button"; b.textContent = q; b.addEventListener("click", function () { ask(q); }); cq.appendChild(b); });
  }
  // WhatsApp из чата — с текстом разговора, чтобы диспетчер сразу видел детали
  // в конце переписки бот сам даёт ссылку на WhatsApp с текстом разговора — диспетчер сразу видит детали
  function waHref() {
    var u = hist.filter(function (h) { return h.role === "user"; }).map(function (h) { return h.content; }).join(". ");
    var t = "Здравствуйте! Пишу с сайта evakuator-daur.kz." + (u ? " " + u.slice(0, 600) : "");
    return "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent(t);
  }
  function ask(text) {
    text = String(text || "").trim(); if (!text || busy) return;
    add("u", text); hist.push({ role: "user", content: text }); cq.innerHTML = "";
    var local = kb(text);
    if (local && local.instant) return say(local.a, local.q);
    if (!apiOk) return say((local || FALLBACK).a, (local || FALLBACK).q);
    busy = true; var t = dots();
    var ctrl = window.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 12000);
    fetch(API + "/api/chat/", { method: "POST", headers: { "content-type": "text/plain;charset=UTF-8" }, body: JSON.stringify({ messages: hist.slice(-12), page: location.pathname }), signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) { if (!j.reply) throw new Error("empty"); clearTimeout(timer); t.remove(); add("b", j.reply); hist.push({ role: "assistant", content: j.reply }); setQuick(local && local.q); busy = false; })
      .catch(function () { clearTimeout(timer); t.remove(); apiOk = false; busy = false; var r = local || FALLBACK; say(r.a, r.q); });
  }
  cf.addEventListener("submit", function (e) { e.preventDefault(); var v = ci.value; ci.value = ""; ask(v); });

  /* ---------- база ответов (работает и без ИИ) ---------- */
  var CALL = "Позвоните " + PH + " или напишите в WhatsApp по ссылке ниже: можно прислать геолокацию и фото.";
  var FALLBACK = { a: "Точнее подскажет диспетчер. " + CALL + " Скажите, где вы, что везём и куда.", q: ["Сколько стоит?", "Как вызвать?"] };
  var KB = [
    { k: ["привет", "здравств", "добрый", "салем", "сәлем"], instant: 1, a: "Здравствуйте! Что нужно: эвакуатор для машины или манипулятор для груза? Подскажите, где вы." },
    { k: ["спасибо", "рахмет"], instant: 1, a: "Пожалуйста! Если понадобится машина, звоните: " + PH + "." },
    { k: ["бот", "робот", "живой", "человек"], instant: 1, a: "Я онлайн-помощник сайта. Связаться с диспетчером: " + CALL },
    { k: ["срочно", "сейчас", "сегодня", "вызвать", "заказать", "приехать", "быстро"], a: "Звоните прямо сейчас: " + PH + ". Скажите, где вы, какая машина и куда везти. Геолокацию можно отправить в WhatsApp.", q: ["Сколько стоит?", "Я на трассе"] },
    { k: ["стоим", "цена", "сколько стоит", "почем", "почём", "прайс", "тариф", "тенге", "₸", "дорого"], a: "Цена зависит от расстояния, автомобиля или веса груза и от того, нужен ли кран. Диспетчер назовёт её до выезда: " + PH + ".", q: ["Машина не на ходу", "Нужен манипулятор"] },
    { pri: 2, k: ["дтп", "авари", "разбил", "удар"], a: "После ДТП забираем машину, когда документы оформлены и её разрешили убрать. Если есть пострадавшие, сначала звоните 112. Подробнее: /evakuator/posle-dtp/.", q: ["Колёса заблокированы", "Сколько стоит?"] },
    { pri: 2, k: ["не заводит", "сломал", "поломк", "заглох", "перегрел", "не на ходу", "не едет"], a: "Довезём до автосервиса, гаража или дома: /evakuator/polomka-na-doroge/. Скажите, где стоит машина и крутятся ли колёса.", q: ["Я на трассе", "Сколько стоит?"] },
    { pri: 3, k: ["кювет", "яма", "застрял", "съехал", "заблокир", "колеса не", "колёса не", "не катит"], a: "Поднимем краном: наша машина сразу и эвакуатор, и манипулятор. Подробнее: /2v1/." },
    { pri: 2, k: ["трасс", "километр", "дорог"], a: "Приедем на трассу. Назовите километровый знак или отправьте геолокацию в WhatsApp, кнопка есть на главной странице." },
    { pri: 2, k: ["внедорож", "джип", "кроссовер", "полный привод", "4x4", "пикап"], a: "Полноприводные везём на платформе целиком, трансмиссия не страдает. Подробнее: /evakuator/vnedorozhniki/." },
    { pri: 2, k: ["автомат", "вариатор", "электро", "буксир", "трос"], a: "Автомат, вариатор и электромобиль безопаснее везти на платформе, а не на тросе. Почему, рассказали здесь: /sovety/buksirovka-avtomata/." },
    { pri: 2, k: ["газел", "спринтер", "микроавтобус", "фургон", "грузовик", "грузовой"], a: "Микроавтобусы, фургоны и лёгкие грузовики перевозим, массу сверяем при звонке: /evakuator/gruzovoy/." },
    { pri: 2, k: ["мото", "квадроцикл", "погрузчик", "трактор", "спецтехник", "компрессор"], a: "Мототехнику и мини-технику возим на платформе: /evakuator/spectehnika/. Скажите примерный вес." },
    { pri: 2, k: ["манипулятор", "кран", "поднять", "стрела", "вылет"], a: "Кран поднимет груз, платформа довезёт, на месте снимем. Скажите вес, размеры и адрес. Подробнее: /manipulyator/.", q: ["Кирпич на поддонах", "Перевезти бытовку", "Сколько стоит?"] },
    { pri: 3, k: ["кирпич", "блок", "поддон", "паллет", "арматур", "труб", "плит", "кольц", "стройматериал", "доск"], a: "Стройматериалы поднимаем, везём и ставим на участок: /manipulyator/strojmaterialy/." },
    { pri: 3, k: ["бытовк", "контейнер", "вагончик", "киоск", "гараж"], a: "Перевозим бытовки, контейнеры, киоски и гаражи: /manipulyator/bytovki-i-kontejnery/. Пришлите фото и размеры." },
    { pri: 3, k: ["станок", "станк", "оборудован", "генератор", "сейф", "котел", "котёл", "емкост", "ёмкост"], a: "Станки и оборудование перевозим на мягких стропах: /manipulyator/oborudovanie/. Вес обычно указан на табличке." },
    { pri: 3, k: ["межгород", "другой город", "алмат", "шымкент", "астан", "караганд", "кызылорд", "туркестан", "талдыкорган", "балхаш", "актоб", "атырау", "актау", "павлодар", "костанай", "кокшетау", "уральск", "усть-камен", "по казахстану"], a: "Возим из Тараза по всему Казахстану и обратно: /mezhgorod/. Скажите оба города и что везём, диспетчер назовёт цену." },
    { k: ["жанатас", "каратау", "шу", "кордай", "мерке", "кулан", "область", "район", "аса"], a: "Работаем по всему Таразу и Жамбылской области: Жанатас, Каратау, Шу, Кордай, Мерке, Кулан. Подробнее: /rajony/." },
    { k: ["ночь", "ночью", "круглосуточ", "24", "выходн", "праздник", "время работы"], a: H24 ? "Работаем круглосуточно, без выходных. " + CALL : "Время уточните у диспетчера: " + PH + "." },
    { k: ["оплат", "kaspi", "каспи", "наличн", "перевод", "карт"], a: "Способ оплаты уточните у диспетчера: " + PH + "." },
    { k: ["номер", "телефон", "контакт", "whatsapp", "ватсап", "позвон"], instant: 1, a: "Телефон и WhatsApp: " + PH + ". Номер можно нажать, ссылка на WhatsApp ниже." }
  ];
  function kb(text) {
    var t = " " + text.toLowerCase().replace(/ё/g, "е") + " ", best = null, sc = 0;
    KB.forEach(function (it) { var s = 0; it.k.forEach(function (k) { if (t.indexOf(k.replace(/ё/g, "е")) > -1) s += k.length; }); s *= it.pri || 1; if (s > sc) { sc = s; best = it; } });
    return best ? { a: best.a, q: best.q, instant: best.instant } : null;
  }

})();

/* ---------- первый экран: эвакуатор или манипулятор ---------- */
(function () {
  var CFG = window.DR || {}, all = function (q) { return Array.prototype.slice.call(document.querySelectorAll(q)); };
  /* заявка одной фразой: слова меняют ответ «как погрузим» и текст для WhatsApp */
  all("[data-phr]").forEach(function (box) {
    var D = JSON.parse(box.getAttribute("data-phr")), f = {}, ans = box.querySelector("[data-ans]"), go = box.querySelector("[data-go]"), kind = "";
    all("select").forEach(function (x) { if (box.contains(x)) f[x.getAttribute("data-f")] = x; });
    var ruler = document.createElement("span"); ruler.style.cssText = "position:absolute;visibility:hidden;white-space:pre;left:0;top:0"; f.what.parentNode.appendChild(ruler);
    var grow = !(window.CSS && CSS.supports && CSS.supports("field-sizing", "content"));
    function fit(x) { if (!grow) return; ruler.textContent = x.value; x.style.width = Math.ceil(ruler.getBoundingClientRect().width + 4) + "px"; }
    function fill(x, L) { x.innerHTML = ""; L.forEach(function (t) { var o = document.createElement("option"); o.textContent = t; x.appendChild(o); }); }
    function upd() {
      var k = f.what.options[f.what.selectedIndex].getAttribute("data-g");
      if (kind && k !== kind) { fill(f.state, D[k][0].map(function (r) { return r[0]; })); fill(f.to, D[k][1]); }
      kind = k;
      D[k][0].forEach(function (r) { if (r[0] === f.state.value) ans.textContent = r[1]; });
      go.href = "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent("Здравствуйте! У меня " + f.what.value + ", " + f.state.value + ". Нахожусь " + f.where.value + ". Отвезти " + f.to.value + ".");
      Object.keys(f).forEach(function (n) { fit(f[n]); });
    }
    Object.keys(f).forEach(function (n) { f[n].addEventListener("change", upd); });
    upd(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(upd); window.addEventListener("resize", upd);
  });
  /* геолокация → WhatsApp: координаты вставляются в сообщение, на сервер не уходят */
  function geo(btn) {
    var box = btn && btn.closest("section,footer") && btn.closest("section,footer").querySelector("[data-geo-s]"), t = function (s) { if (box) box.textContent = s; };
    if (!navigator.geolocation) return t("Телефон не отдаёт геолокацию. Напишите адрес или километр трассы в WhatsApp.");
    t("Определяем, где вы…"); if (btn) btn.disabled = true;
    navigator.geolocation.getCurrentPosition(function (p) {
      if (btn) btn.disabled = false; t("");
      var u = "https://maps.google.com/?q=" + p.coords.latitude.toFixed(6) + "," + p.coords.longitude.toFixed(6);
      if (window.__hit) window.__hit("wa");
      location.href = "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent("Здравствуйте! Нужна машина, я здесь: " + u);
    }, function () { if (btn) btn.disabled = false; t("Не получилось определить место. Разрешите доступ к геолокации или напишите адрес в WhatsApp."); }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 30000 });
  }
  all("[data-geo]").forEach(function (b) { b.addEventListener("click", function () { geo(b); }); });
  if (/[?&]do=geo/.test(location.search)) { var g = document.querySelector("[data-geo]"); if (g) geo(g); }
})();
