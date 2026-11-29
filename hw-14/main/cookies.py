# Допоміжні функції для cookies.
# Значення кодуємо через quote, бо в cookie не можна писати кирилицю і пробіли.
import json
from urllib.parse import quote, unquote

DAY = 24 * 60 * 60

# терміни дії cookies (у секундах)
NAME_AGE = 7 * DAY        # ім'я — 7 днів
VISIT_AGE = 30 * DAY      # лічильник, останній візит, історія — 30 днів
SETTINGS_AGE = 365 * DAY  # тема, мова, правила — рік

HISTORY_SIZE = 10  # скільки останніх відвідувань зберігаємо


def set_text(response, key, value, max_age):
    response.set_cookie(key, quote(str(value)), max_age=max_age, samesite="Lax")


def get_text(request, key, default=""):
    value = request.COOKIES.get(key)
    if value is None:
        return default
    return unquote(value)


def get_history(request):
    try:
        data = json.loads(get_text(request, "visit_history", "[]"))
    except ValueError:
        return []
    if not isinstance(data, list):
        return []
    return data


def set_history(response, items):
    set_text(response, "visit_history", json.dumps(items[-HISTORY_SIZE:], ensure_ascii=False), VISIT_AGE)


def is_service_path(path):
    # статика, іконка і адмінка — не рахуємо
    return path.startswith("/static/") or path.startswith("/admin/") or path == "/favicon.ico"
