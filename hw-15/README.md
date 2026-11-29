# hw-15 — DRF: Category + PostgreSQL

Код взятий з репозиторію викладача [DRF_PV521](https://github.com/ifelseiforelif/DRF_PV521),
до нього додана модель `Category` і CRUD через `APIView`.

## Що додано
- модель `Category` (`id` — UUID, `name`), таблиця `drf_categories`
- міграція `api/migrations/0003_category.py`
- серіалізатор `CategorySerializer` (`api/serializers.py`)
- клас `CategoryAPIView(APIView)` (`api/views.py`) з усіма CRUD операціями
- база даних PostgreSQL замість SQLite

## Ендпоінти
| Метод | URL | Що робить |
|---|---|---|
| GET | `/api/categories/` | список категорій |
| POST | `/api/categories/` | створити категорію (`{"name": "..."}`) |
| GET | `/api/categories/<uuid>/` | одна категорія |
| PUT | `/api/categories/<uuid>/` | оновити |
| PATCH | `/api/categories/<uuid>/` | часткове оновлення |
| DELETE | `/api/categories/<uuid>/` | видалити (204) |

## Запуск
1. Скопіювати `.env.example` в `.env` і вписати свій пароль від PostgreSQL.
2. Запустити PostgreSQL (якщо є Docker): `docker compose up -d`
   або використати встановлений PostgreSQL і створити базу `drf_db`.
3. Далі:
```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Тести: `python manage.py test api`
