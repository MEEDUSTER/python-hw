"""Робота з API країн.

Основне API - countrylayer (колишній restcountries.eu) на новій платформі
APILayer. Ключ COUNTRY_API_KEY береться з файлу .env (див. settings.py).

На безкоштовному тарифі доступний тільки запит /all (100 запитів на місяць)
і в ньому мало полів: назва, коди, столиця, регіон, телефонний код, домен.
Тому робимо ОДИН запит /all, зберігаємо відповідь у файл
countrylayer_cache.json на добу, а країну/регіон/столицю/мову шукаємо вже
у цьому списку самі.
Населення, мови, валюти, прапор і т.д. дотягуємо з безкоштовного дзеркала
restcountries v3.1. Якщо countrylayer не працює - беремо все з дзеркала.
Інформацію про столицю додатково беремо з Open-Meteo Geocoding API
та з української Вікіпедії.
"""
import json
import time

import requests
from django.conf import settings

COUNTRYLAYER_URL = "https://api.apilayer.net/countrylayer/v2/all"
RESERVE_URL = "https://studies.cs.helsinki.fi/restcountries/api/all"
GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WIKI_URL = "https://uk.wikipedia.org/api/rest_v1/page/summary/"

HEADERS = {"User-Agent": "itstep-hw11-countries/1.0"}

CACHE_FILE = settings.BASE_DIR / "countrylayer_cache.json"
CACHE_FILE_SECONDS = 24 * 60 * 60   # countrylayer - раз на добу
CACHE_SECONDS = 60 * 60             # дзеркало - раз на годину

REGIONS = {
    "Africa": "Африка",
    "Americas": "Америка",
    "Asia": "Азія",
    "Europe": "Європа",
    "Oceania": "Океанія",
    "Antarctic": "Антарктика",
}

# код ISO 639-1, код ISO 639-3 (як у дзеркалі), назва
LANGUAGES = [
    ("uk", "ukr", "Українська"),
    ("en", "eng", "Англійська"),
    ("es", "spa", "Іспанська"),
    ("de", "deu", "Німецька"),
    ("fr", "fra", "Французька"),
    ("ar", "ara", "Арабська"),
    ("pt", "por", "Португальська"),
    ("ru", "rus", "Російська"),
    ("it", "ita", "Італійська"),
    ("zh", "zho", "Китайська"),
    ("pl", "pol", "Польська"),
    ("nl", "nld", "Нідерландська"),
    ("tr", "tur", "Турецька"),
    ("ro", "ron", "Румунська"),
    ("hi", "hin", "Гінді"),
    ("sw", "swa", "Суахілі"),
]


class ApiError(Exception):
    pass


# кеш дзеркала в памяті
cache = {"mirror": None, "time": 0}

# звідки реально прийшли дані останнім разом (показуємо внизу сторінки)
last_source = {"name": ""}


def get_json(url, params=None):
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
    except requests.RequestException:
        raise ApiError("Немає зʼєднання з сервером API.")
    try:
        data = r.json()
    except ValueError:
        raise ApiError("API повернуло незрозумілу відповідь (код %s)." % r.status_code)
    return r.status_code, data


# ---------- countrylayer ----------

def read_cache_file():
    if not CACHE_FILE.exists():
        return None, 0
    try:
        data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except ValueError:
        return None, 0
    return data, CACHE_FILE.stat().st_mtime


def countrylayer_all():
    """Список країн з countrylayer. Справжній запит - максимум раз на добу."""
    data, saved = read_cache_file()
    if data and time.time() - saved < CACHE_FILE_SECONDS:
        return data
    if not settings.COUNTRY_API_KEY:
        if data:
            return data
        raise ApiError("Ключ countrylayer не вказано у .env.")
    try:
        code, fresh = get_json(COUNTRYLAYER_URL, {"access_key": settings.COUNTRY_API_KEY})
    except ApiError:
        fresh, code = None, 0
    if isinstance(fresh, list) and fresh:
        CACHE_FILE.write_text(json.dumps(fresh, ensure_ascii=False), encoding="utf-8")
        return fresh
    # не вийшло - беремо старий кеш, якщо він є
    if data:
        return data
    if isinstance(fresh, dict) and "error" in fresh:
        err = fresh["error"]
        raise ApiError("countrylayer: " + str(err.get("message", err)))
    raise ApiError("countrylayer не відповів (код %s)." % code)


def from_v2(c):
    """Країна з countrylayer у свій простий словник (тільки те, що є на free)."""
    return {
        "name": c.get("name", ""),
        "official": "",
        "code": c.get("alpha3Code", ""),
        "code2": c.get("alpha2Code", ""),
        "capital": c.get("capital", ""),
        "region": c.get("region", ""),
        "subregion": "",
        "population": None,
        "area": None,
        "languages": [],
        "currencies": [],
        "borders": [],
        "timezones": [],
        "calling": ", ".join("+" + x for x in c.get("callingCodes", []) if x),
        "domain": ", ".join(c.get("topLevelDomain", []) or []),
        "flag": "",
        "latlng": [],
        "lang_codes": [],
    }


# ---------- дзеркало restcountries v3.1 ----------

def from_v3(c):
    curr = []
    for code, x in (c.get("currencies") or {}).items():
        curr.append("%s (%s)" % (x.get("name", ""), code))
    idd = c.get("idd") or {}
    calling = ""
    if idd.get("root"):
        suf = idd.get("suffixes") or [""]
        calling = idd["root"] + (suf[0] if len(suf) == 1 else "")
    capital = c.get("capital") or [""]
    cap_info = c.get("capitalInfo") or {}
    return {
        "name": c["name"]["common"],
        "official": c["name"].get("official", ""),
        "code": c.get("cca3", ""),
        "code2": c.get("cca2", ""),
        "capital": capital[0],
        "region": c.get("region", ""),
        "subregion": c.get("subregion", ""),
        "population": c.get("population"),
        "area": c.get("area"),
        "languages": list((c.get("languages") or {}).values()),
        "currencies": curr,
        "borders": c.get("borders", []),
        "timezones": c.get("timezones", []),
        "calling": calling,
        "domain": ", ".join(c.get("tld", []) or []),
        "flag": (c.get("flags") or {}).get("png", ""),
        "latlng": cap_info.get("latlng") or c.get("latlng", []),
        "lang_codes": list((c.get("languages") or {}).keys()),
    }


def mirror_all():
    now = time.time()
    if cache["mirror"] is None or now - cache["time"] > CACHE_SECONDS:
        code, data = get_json(RESERVE_URL)
        if code != 200 or not isinstance(data, list):
            raise ApiError("Запасне API повернуло помилку (код %s)." % code)
        cache["mirror"] = [from_v3(c) for c in data]
        cache["time"] = now
    return cache["mirror"]


# ---------- збираємо все разом ----------

def all_countries():
    try:
        base = [from_v2(c) for c in countrylayer_all()]
    except ApiError:
        base = None

    try:
        mirror = {c["code"]: c for c in mirror_all()}
    except ApiError:
        mirror = None

    if base is None and mirror is None:
        raise ApiError("Не відповідає ні countrylayer, ні запасне API.")

    if base is None:
        last_source["name"] = "restcountries v3.1 (запасне API, countrylayer не відповів)"
        return sorted(mirror.values(), key=lambda c: c["name"])

    if mirror is None:
        last_source["name"] = "countrylayer.com (без додаткових полів - запасне API не відповіло)"
    else:
        last_source["name"] = ("countrylayer.com (список, коди, столиці, регіони) + "
                               "restcountries v3.1 (населення, мови, валюти, прапор)")
        for c in base:
            extra = mirror.get(c["code"])
            if not extra:
                continue
            for key in ("official", "subregion", "population", "area", "languages",
                        "currencies", "borders", "timezones", "flag", "latlng", "lang_codes"):
                c[key] = extra[key]
            if not c["region"]:
                c["region"] = extra["region"]

    for c in base:
        if c["region"] == "Polar":
            c["region"] = "Antarctic"
    return sorted(base, key=lambda c: c["name"])


def country_by_code(code):
    code = code.upper()
    for c in all_countries():
        if c["code"] == code:
            return c
    return None


def countries_by_region(region):
    return [c for c in all_countries() if c["region"] == region]


def countries_by_capital(capital):
    return [c for c in all_countries() if c["capital"].lower() == capital.lower()]


def countries_by_language(code1, code3):
    return [c for c in all_countries() if code3 in c["lang_codes"]]


def capital_info(capital, country_code2):
    """Повна інформація про місто-столицю: Open-Meteo + Вікіпедія."""
    info = {}
    # у countrylayer деякі назви старі (наприклад Kiev), тому пробуємо
    # ще й назву з дзеркала
    names = [capital]
    try:
        for c in mirror_all():
            if c["code2"] == country_code2 and c["capital"] and c["capital"] != capital:
                names.append(c["capital"])
    except ApiError:
        pass
    city = None
    for name in names:
        code, data = get_json(GEO_URL, {"name": name, "count": 10, "language": "uk"})
        results = data.get("results", []) if isinstance(data, dict) else []
        for r in results:
            if r.get("country_code", "").upper() == country_code2.upper():
                # PPLC - це саме столиця
                if city is None or r.get("feature_code") == "PPLC":
                    city = r
        if city and city.get("feature_code") == "PPLC":
            break
    if city:
        info = {
            "name_uk": city.get("name", capital),
            "lat": city.get("latitude"),
            "lng": city.get("longitude"),
            "elevation": city.get("elevation"),
            "population": city.get("population"),
            "timezone": city.get("timezone", ""),
            "admin": city.get("admin1", ""),
            "country": city.get("country", ""),
        }
    # опис з української вікіпедії, якщо знайдеться
    title = info.get("name_uk", capital)
    try:
        code, wiki = get_json(WIKI_URL + title.replace(" ", "_"))
        if code == 200 and wiki.get("extract"):
            info["wiki_text"] = wiki["extract"]
            info["wiki_url"] = wiki.get("content_urls", {}).get("desktop", {}).get("page", "")
            info["wiki_img"] = (wiki.get("thumbnail") or {}).get("source", "")
    except ApiError:
        pass
    return info
