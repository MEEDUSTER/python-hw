from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("forget/", views.forget_name, name="forget_name"),
    path("settings/", views.settings_page, name="settings"),
    path("theme/<str:theme>/", views.set_theme, name="set_theme"),
    path("lang/<str:lang>/", views.set_lang, name="set_lang"),
    path("statistics/", views.statistics, name="statistics"),
    path("history/", views.history, name="history"),
    path("rules/", views.rules, name="rules"),
]
