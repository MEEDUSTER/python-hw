from .cookies import get_text
from .texts import LANGS, get_lang, get_texts


def cabinet(request):
    # ці змінні доступні в усіх шаблонах
    theme = request.COOKIES.get("theme", "light")
    if theme not in ("light", "dark"):
        theme = "light"
    return {
        "t": get_texts(request),
        "lang": get_lang(request),
        "langs": LANGS,
        "theme": theme,
        "user_name": get_text(request, "user_name"),
    }
