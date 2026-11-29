# hw-14 — Особистий кабінет користувача (Django, Cookies, Middleware)

## Запуск

```
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Сторінки

- `/rules/` — правила (без cookie `accepted_rules` усі сторінки ведуть сюди)
- `/` — головна: ввід імені або привітання, видалення cookie з ім'ям
- `/settings/` — тема (світла / темна) і мова (UA / EN)
- `/statistics/` — ім'я, кількість відвідувань, тема, останнє відвідування
- `/history/` — історія останніх 10 відвідувань

## Middleware (`main/middleware.py`)

- `RateLimitMiddleware` — не більше 10 запитів за хвилину, інакше 429
- `VisitMiddleware` — лічильник `visit_count` (30 днів)
- `LastVisitMiddleware` — `last_visit` і `visit_history`
- `RulesMiddleware` — перенаправлення на `/rules/`
