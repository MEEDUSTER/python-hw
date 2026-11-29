# hw-13 — Продажі фірми (Django)

## Запуск

```
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py demo_data
python manage.py runserver
```

Вивести пов'язані дані в консоль (запити через ORM):

```
python manage.py show_sales
```

## Сторінки

- `/` — звіт: який товар, коли, ким і в якого продавця куплений (з фільтрами)
- `/stats/` — статистика по продавцях, товарах і покупцях
- `/buyers/`, `/sellers/`, `/products/` — списки, по кліку — деталі
- `/sales/add/`, `/buyers/add/`, `/sellers/add/`, `/products/add/` — форми додавання
- `/admin/` — адмінка
