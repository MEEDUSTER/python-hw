from django.urls import path

from . import views

urlpatterns = [
    path("", views.country_list, name="country_list"),
    path("country/<str:code>/", views.country_detail, name="country_detail"),
    path("country/<str:code>/capital/", views.capital_detail, name="capital_detail"),
    path("regions/", views.region_list, name="region_list"),
    path("regions/<str:region>/", views.region_detail, name="region_detail"),
    path("languages/", views.language_list, name="language_list"),
    path("languages/<str:code>/", views.language_detail, name="language_detail"),
]
