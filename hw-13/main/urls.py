from django.urls import path

from . import views

urlpatterns = [
    path("", views.sales_report, name="sales_report"),
    path("sales/add/", views.sale_add, name="sale_add"),
    path("stats/", views.stats, name="stats"),
    path("buyers/", views.buyer_list, name="buyer_list"),
    path("buyers/add/", views.buyer_add, name="buyer_add"),
    path("buyers/<int:pk>/", views.buyer_detail, name="buyer_detail"),
    path("sellers/", views.seller_list, name="seller_list"),
    path("sellers/add/", views.seller_add, name="seller_add"),
    path("sellers/<int:pk>/", views.seller_detail, name="seller_detail"),
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_add, name="product_add"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
]
