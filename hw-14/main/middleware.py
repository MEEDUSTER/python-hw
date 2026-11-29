import time

from django.shortcuts import redirect, render
from django.utils import timezone

from .cookies import VISIT_AGE, get_history, get_text, is_service_path, set_history, set_text
from .texts import get_texts

RATE_LIMIT = 10      # максимум запитів
RATE_WINDOW = 60     # за 60 секунд


class RateLimitMiddleware:
    """Не більше 10 запитів за хвилину від одного браузера (рахуємо в cookies)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if is_service_path(request.path):
            return self.get_response(request)

        now = int(time.time())
        try:
            start = int(request.COOKIES.get("rl_start", now))
            count = int(request.COOKIES.get("rl_count", 0))
        except ValueError:
            start, count = now, 0

        # хвилина минула — починаємо рахувати заново
        if now - start >= RATE_WINDOW or start > now:
            start, count = now, 0
        count += 1

        if count > RATE_LIMIT:
            wait = RATE_WINDOW - (now - start)
            message = get_texts(request)["limit_text"].format(sec=wait)
            response = render(request, "main/too_many.html", {"message": message}, status=429)
            response["Retry-After"] = str(wait)
        else:
            response = self.get_response(request)

        response.set_cookie("rl_start", str(start), max_age=RATE_WINDOW)
        response.set_cookie("rl_count", str(count), max_age=RATE_WINDOW)
        return response


class VisitMiddleware:
    """Лічильник відвідувань у cookie visit_count (30 днів)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if is_service_path(request.path):
            return self.get_response(request)

        # якщо cookie немає — 1, якщо є — +1
        try:
            count = int(request.COOKIES.get("visit_count", 0)) + 1
        except ValueError:
            count = 1
        request.visit_count = count  # щоб view бачив нове значення

        response = self.get_response(request)
        response.set_cookie("visit_count", str(count), max_age=VISIT_AGE)
        return response


class LastVisitMiddleware:
    """Зберігає дату і час останнього відвідування та історію сторінок."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if is_service_path(request.path):
            return self.get_response(request)

        # спочатку запам'ятовуємо попередній візит, щоб показати його на статистиці
        request.previous_visit = get_text(request, "last_visit")
        history = get_history(request)

        response = self.get_response(request)

        now = timezone.localtime().strftime("%d.%m.%Y %H:%M:%S")
        set_text(response, "last_visit", now, VISIT_AGE)

        # в історію пишемо тільки нормально відкриті сторінки
        if request.method == "GET" and response.status_code == 200:
            history.append({"time": now, "path": request.path})
            set_history(response, history)
        return response


class RulesMiddleware:
    """Без cookie accepted_rules пускаємо тільки на сторінку правил."""

    allowed = ("/rules/", "/lang/", "/theme/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if (
            request.COOKIES.get("accepted_rules") != "yes"
            and not is_service_path(path)
            and not path.startswith(self.allowed)
        ):
            return redirect("/rules/")
        return self.get_response(request)
