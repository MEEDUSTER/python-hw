from django.contrib import admin

from .models import Buyer, Product, Sale, Seller


@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "phone", "email"]
    search_fields = ["last_name", "first_name"]


@admin.register(Seller)
class SellerAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "position", "hired", "phone"]
    list_filter = ["position"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "price", "stock"]


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ["date", "product", "buyer", "seller", "quantity", "amount"]
    list_filter = ["seller", "product"]
    list_select_related = ["buyer", "seller", "product"]
