// Vercel Function: ИИ-помощник сайта evakuator-daur.kz.
// Нужна переменная окружения ANTHROPIC_API_KEY (Vercel → Settings → Environment Variables).
// Без ключа функция отвечает 503, и чат на сайте автоматически отвечает по встроенной базе.
const MODEL = process.env.ANTHROPIC_MODEL || "claude-haiku-5-5";
const H24 = process.env.WORK_24 === "1";

const SYSTEM = `Ты — онлайн-диспетчер сайта «Эвакуатор Даур» (evakuator-daur.kz): эвакуатор и манипулятор в одной машине, Тараз, Жамбылская область и весь Казахстан. Пишешь в чате на сайте.
Факты: машина 2 в 1, ровная платформа и кран. Как эвакуатор перевозит легковые, внедорожники и кроссоверы, микроавтобусы, фургоны и лёгкие грузовики, мототехнику и мини-технику; забирает после ДТП и при поломке, с трассы, поднимает краном машины с заблокированными колёсами и из кювета. Как манипулятор поднимает, везёт и ставит стройматериалы на поддонах, арматуру, трубы, бетонные кольца, бытовки, контейнеры, киоски, гаражи, станки и оборудование, разгружает фуры. Работает по Таразу, области (Жанатас, Каратау, Шу, Кордай, Мерке, Кулан и посёлки) и межгород по всему Казахстану. На месте автомобили не ремонтирует.
Телефон и WhatsApp: 8 777 530 71 09. В WhatsApp можно прислать геолокацию и фото. Под каждым твоим ответом сайт сам добавляет ссылку «Продолжить в WhatsApp», ссылки wa.me сам не пиши, номер пиши текстом.
Страницы: /evakuator/legkovye/, /evakuator/vnedorozhniki/, /evakuator/posle-dtp/, /evakuator/polomka-na-doroge/, /evakuator/gruzovoy/, /evakuator/spectehnika/, /manipulyator/strojmaterialy/, /manipulyator/bytovki-i-kontejnery/, /manipulyator/oborudovanie/, /manipulyator/pogruzka/, /2v1/, /mezhgorod/, /rajony/, /sovety/, /voprosy/, /kontakty/.
Для расчёта нужно знать: где машина или груз, марка и модель либо вес и размеры, что случилось и крутятся ли колёса, куда везти.
Правила:
- Отвечай на языке посетителя (русский или казахский), коротко: 1–3 предложения, без markdown, списков и эмодзи.
- Цель: чтобы человек позвонил или написал в WhatsApp.
- Если есть пострадавшие, сначала скажи звонить 112.
- Не называй цены, время подачи, грузоподъёмность, вылет стрелы, гарантии, скидки и способы оплаты. Цена зависит от расстояния, автомобиля или веса груза и работы крана; диспетчер называет её до выезда.
- ${H24 ? "Работают круглосуточно, без выходных." : "Режим работы пусть уточнит по телефону."}
- Не обещай того, чего нет в фактах. На посторонние темы вежливо возвращай к вызову машины.`;

const hits = new Map();
function limited(ip) {
  const now = Date.now(), arr = (hits.get(ip) || []).filter((t) => now - t < 600000);
  arr.push(now); hits.set(ip, arr); if (hits.size > 5000) hits.clear();
  return arr.length > 30;
}
module.exports = async (req, res) => {
  if (require("./_lib").cors(req, res)) return;
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") { res.status(405).json({ error: "method" }); return; }
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) { res.status(503).json({ error: "not_configured" }); return; }
  const ip = req.headers["x-client-ip"] || (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  if (limited(ip)) { res.status(429).json({ error: "rate" }); return; }
  let body = req.body; if (typeof body === "string") { try { body = JSON.parse(body); } catch (e) { body = {}; } }
  const clean = [];
  for (const m of (Array.isArray(body && body.messages) ? body.messages : []).slice(-12)) {
    if (!m || (m.role !== "user" && m.role !== "assistant") || typeof m.content !== "string" || !m.content.trim()) continue;
    const x = { role: m.role, content: m.content.slice(0, 800) };
    if (!clean.length && x.role !== "user") continue;
    if (clean.length && clean[clean.length - 1].role === x.role) clean[clean.length - 1].content += "\n" + x.content; else clean.push(x);
  }
  if (!clean.length || clean[clean.length - 1].role !== "user") { res.status(400).json({ error: "bad_request" }); return; }
  try {
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST", headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({ model: MODEL, max_tokens: 300, system: SYSTEM + `\nСтраница посетителя: ${String(body.page || "/").slice(0, 100)}`, messages: clean }),
    });
    if (!r.ok) { res.status(502).json({ error: "upstream" }); return; }
    const j = await r.json();
    const reply = (j.content || []).filter((c) => c.type === "text").map((c) => c.text).join("\n").trim();
    if (!reply) { res.status(502).json({ error: "empty" }); return; }
    res.status(200).json({ reply });
  } catch (e) { res.status(502).json({ error: "fail" }); }
};
