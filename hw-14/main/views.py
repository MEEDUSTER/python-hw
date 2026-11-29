from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cookies import NAME_AGE, SETTINGS_AGE, get_history, get_text, set_text
from .texts import LANGS, get_texts


def go_back(request, default="/"):
    # повертаємось на сторінку, з якої прийшли
    url = request.GET.get("next") or request.META.get("HTTP_REFERER") or default
    if not url_has_allowed_host_and_scheme(url, allowed_hosts={request.get_host()}):
        url = default
    return redirect(url)


def index(request):
    t = get_texts(request)
    name = get_text(request, "user_name")
    error = ""

    if request.method == "POST":
        new_name = request.POST.get("name", "").strip()
        if not new_name:
            error = t["name_empty"]
        elif len(new_name) > 30:
            error = t["name_long"]
        else:
            response = redirect("index")
            set_text(response, "user_name", new_name, NAME_AGE)  # 7 днів
            return response

    greeting = ""
    if name:
        greeting = t["greeting"].format(name=name)

    return render(request, "main/index.html", {
        "page": "home",
        "name": name,
        "greeting": greeting,
        "error": error,
        "visits": t["your_visits"].format(count=request.visit_count),
    })


@require_POST
def forget_name(request):
    response = redirect("index")
    response.delete_cookie("user_name")
    return response


def settings_page(request):
    return render(request, "main/settings.html", {"page": "settings"})


def set_theme(request, theme):
    response = go_back(request)
    if theme in ("light", "dark"):
        response.set_cookie("theme", theme, max_age=SETTINGS_AGE)
    return response


def set_lang(request, lang):
    response = go_back(request)
    if lang in LANGS:
        response.set_cookie("lang", lang, max_age=SETTINGS_AGE)
    return response


def statistics(request):
    t = get_texts(request)
    theme = request.COOKIES.get("theme", "light")
    theme_name = t["theme_dark"] if theme == "dark" else t["theme_light"]
    return render(request, "main/statistics.html", {
        "page": "stats",
        "name": get_text(request, "user_name") or t["no_name"],
        "visits": request.visit_count,
        "theme_name": theme_name,
        "lang_name": LANGS.get(request.COOKIES.get("lang", "uk"), LANGS["uk"]),
        "last_visit": request.previous_visit or t["first_visit"],
    })


def history(request):
    items = list(reversed(get_history(request)))  # нові зверху
    return render(request, "main/history.html", {"page": "history", "items": items})


def rules(request):
    if request.method == "POST":
        response = redirect("index")
        response.set_cookie("accepted_rules", "yes", max_age=SETTINGS_AGE)
        return response
    accepted = request.COOKIES.get("accepted_rules") == "yes"
    return render(request, "main/rules.html", {"page": "rules", "accepted": accepted})
