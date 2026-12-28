# evakuator-daur.kz

Сайт «Эвакуатор Даур»: эвакуатор и манипулятор в Таразе, межгород по всему Казахстану.

Тексты, цены, города и телефон лежат в `src/data.py`. Страницы собирает `python3 src/build.py` в папку `dist`, Vercel делает это сам при каждом пуше в `main`.

Картинки для соцсетей: `python3 src/render_brand.py` после сборки. 3D-сцены: `tools/scene3d.py`, затем `tools/compose.py`.

Переменные Vercel: `ANTHROPIC_API_KEY` для чата, `TG_BOT_TOKEN` и `STATS_PASSWORD` для бота и панели, база Redis для статистики. Без них чат отвечает по встроенной базе ответов.

Google-тег и метка конверсии: `GTM` и `GADS` в `src/data.py`.
