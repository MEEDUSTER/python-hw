from django.http import Http404
from django.shortcuts import redirect, render

from . import api


def show_error(request, error, page=""):
    return render(
        request,
        "main/error.html",
        {"error": error, "page": page},
        status=503,
    )


def country_list(request):
    query = request.GET.get("q", "").strip()
    try:
        countries = api.all_countries()
    except api.ApiError as e:
        return show_error(request, e, "countries")
    if query:
        countries = [c for c in countries if query.lower() in c["name"].lower()]
    return render(
        request,
        "main/country_list.html",
        {
            "countries": countries,
            "query": query,
            "page": "countries",
            "source": api.last_source["name"],
        },
    )


def country_detail(request, code):
    try:
        country = api.country_by_code(code)
    except api.ApiError as e:
        return show_error(request, e, "countries")
    if country is None:
        raise Http404("Країну не знайдено")
    return render(
        request,
        "main/country_detail.html",
        {
            "c": country,
            "region_uk": api.REGIONS.get(country["region"], country["region"]),
            "page": "countries",
            "source": api.last_source["name"],
        },
    )


def region_list(request):
    regions = []
    for key, name in api.REGIONS.items():
        regions.append({"key": key, "name": name})
    return render(request, "main/region_list.html", {"regions": regions, "page": "regions"})


def region_detail(request, region):
    if region not in api.REGIONS:
        raise Http404("Такого регіону немає")
    try:
        countries = api.countries_by_region(region)
    except api.ApiError as e:
        return show_error(request, e, "regions")

    # трохи статистики по регіону
    population = 0
    area = 0
    subregions = {}
    for c in countries:
        population += c["population"] or 0
        area += c["area"] or 0
        sub = c["subregion"] or "Без підрегіону"
        subregions.setdefault(sub, []).append(c)

    return render(
        request,
        "main/region_detail.html",
        {
            "region": region,
            "region_uk": api.REGIONS[region],
            "countries": countries,
            "count": len(countries),
            "population": population,
            "area": round(area),
            "subregions": sorted(subregions.items()),
            "page": "regions",
            "source": api.last_source["name"],
        },
    )


def capital_detail(request, code):
    try:
        country = api.country_by_code(code)
        if country is None or not country["capital"]:
            raise Http404("Столицю не знайдено")
        capital = country["capital"]
        # перевіряємо через API, чия це столиця
        same = api.countries_by_capital(capital)
        source = api.last_source["name"]
        info = api.capital_info(capital, country["code2"])
    except api.ApiError as e:
        return show_error(request, e, "countries")
    return render(
        request,
        "main/capital_detail.html",
        {
            "capital": capital,
            "country": country,
            "same": same,
            "info": info,
            "page": "countries",
            "source": source,
        },
    )


def language_list(request):
    # з форми приходить ?lang=es
    code = request.GET.get("lang")
    if code:
        return redirect("language_detail", code=code)
    return render(
        request,
        "main/language_list.html",
        {"languages": api.LANGUAGES, "page": "languages"},
    )


def language_detail(request, code):
    lang = None
    for l in api.LANGUAGES:
        if l[0] == code:
            lang = l
    if lang is None:
        raise Http404("Такої мови немає у списку")
    try:
        countries = api.countries_by_language(lang[0], lang[1])
    except api.ApiError as e:
        return show_error(request, e, "languages")
    return render(
        request,
        "main/language_detail.html",
        {
            "lang": lang,
            "languages": api.LANGUAGES,
            "countries": countries,
            "page": "languages",
            "source": api.last_source["name"],
        },
    )
