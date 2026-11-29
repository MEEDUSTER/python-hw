from django.contrib import messages
from django.db import transaction
from django.db.models import Count, F, Max, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BuyerForm, ProductForm, SaleFilterForm, SaleForm, SellerForm
from .models import Buyer, Product, Sale, Seller


def sales_report(request):
    # головний звіт: який товар, коли, ким куплений і у якого продавця
    # select_related робить один запит з JOIN на покупця, продавця і товар
    sales = Sale.objects.select_related("buyer", "seller", "product").order_by("-date", "-id")

    form = SaleFilterForm(request.GET or None)
    if form.is_valid():
        data = form.cleaned_data
        if data["buyer"]:
            sales = sales.filter(buyer=data["buyer"])
        if data["seller"]:
            sales = sales.filter(seller=data["seller"])
        if data["product"]:
            sales = sales.filter(product=data["product"])
        if data["date_from"]:
            sales = sales.filter(date__gte=data["date_from"])
        if data["date_to"]:
            sales = sales.filter(date__lte=data["date_to"])

    # підсумок по відфільтрованих продажах
    total = sales.aggregate(count=Count("id"), amount=Sum("amount"), qty=Sum("quantity"))

    return render(request, "main/sales_report.html", {
        "page": "sales",
        "sales": sales,
        "form": form,
        "total": total,
    })


def sale_add(request):
    form = SaleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            # беремо товар з блокуванням, щоб не продати більше ніж є
            product = Product.objects.select_for_update().get(pk=form.cleaned_data["product"].pk)
            sale = form.save(commit=False)
            if sale.quantity > product.stock:
                form.add_error("quantity", f"На складі лише {product.stock} шт.")
            else:
                sale.amount = product.price * sale.quantity
                sale.save()
                # зменшуємо залишок на складі
                Product.objects.filter(pk=product.pk).update(stock=F("stock") - sale.quantity)
                messages.success(request, f"Продаж додано: {product.name}, {sale.amount} грн.")
                return redirect("sales_report")
    return render(request, "main/form.html", {
        "page": "sale_add", "form": form, "title": "Новий продаж", "back": "sales_report",
    })


def stats(request):
    # annotate рахує кількість і суму продажів для кожного запису
    sellers = (Seller.objects
               .annotate(sales_count=Count("sales"), sales_sum=Sum("sales__amount"))
               .order_by(F("sales_sum").desc(nulls_last=True)))
    products = (Product.objects
                .annotate(sales_count=Count("sales"), sold_qty=Sum("sales__quantity"),
                          sales_sum=Sum("sales__amount"))
                .order_by(F("sold_qty").desc(nulls_last=True)))
    buyers = (Buyer.objects
              .annotate(sales_count=Count("sales"), sales_sum=Sum("sales__amount"),
                        last_date=Max("sales__date"))
              .order_by(F("sales_sum").desc(nulls_last=True)))
    total = Sale.objects.aggregate(count=Count("id"), amount=Sum("amount"))
    return render(request, "main/stats.html", {
        "page": "stats", "sellers": sellers, "products": products, "buyers": buyers, "total": total,
    })


# ---------- покупці ----------

def buyer_list(request):
    buyers = Buyer.objects.annotate(sales_count=Count("sales"), sales_sum=Sum("sales__amount"))
    return render(request, "main/buyer_list.html", {"page": "buyers", "buyers": buyers})


def buyer_detail(request, pk):
    buyer = get_object_or_404(Buyer, pk=pk)
    # зворотний зв'язок buyer.sales: що купив, коли і в якого продавця
    sales = buyer.sales.select_related("product", "seller").order_by("-date")
    total = sales.aggregate(amount=Sum("amount"), qty=Sum("quantity"))
    return render(request, "main/buyer_detail.html", {
        "page": "buyers", "buyer": buyer, "sales": sales, "total": total,
    })


def buyer_add(request):
    form = BuyerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        buyer = form.save()
        messages.success(request, f"Покупця {buyer} додано.")
        return redirect("buyer_list")
    return render(request, "main/form.html", {
        "page": "buyer_add", "form": form, "title": "Новий покупець", "back": "buyer_list",
    })


# ---------- продавці ----------

def seller_list(request):
    sellers = Seller.objects.annotate(sales_count=Count("sales"), sales_sum=Sum("sales__amount"))
    return render(request, "main/seller_list.html", {"page": "sellers", "sellers": sellers})


def seller_detail(request, pk):
    seller = get_object_or_404(Seller, pk=pk)
    # що продав продавець, кому і коли
    sales = seller.sales.select_related("product", "buyer").order_by("-date")
    total = sales.aggregate(amount=Sum("amount"), qty=Sum("quantity"), count=Count("id"))
    # які товари і скільки продав (group by товару)
    by_product = (sales.values("product__name")
                  .annotate(qty=Sum("quantity"), amount=Sum("amount"))
                  .order_by("-amount"))
    return render(request, "main/seller_detail.html", {
        "page": "sellers", "seller": seller, "sales": sales, "total": total, "by_product": by_product,
    })


def seller_add(request):
    form = SellerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        seller = form.save()
        messages.success(request, f"Продавця {seller} додано.")
        return redirect("seller_list")
    return render(request, "main/form.html", {
        "page": "seller_add", "form": form, "title": "Новий продавець", "back": "seller_list",
    })


# ---------- товари ----------

def product_list(request):
    products = Product.objects.annotate(sold_qty=Sum("sales__quantity"), sales_sum=Sum("sales__amount"))
    return render(request, "main/product_list.html", {"page": "products", "products": products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    # хто купив цей товар, коли і у кого
    sales = product.sales.select_related("buyer", "seller").order_by("-date")
    total = sales.aggregate(amount=Sum("amount"), qty=Sum("quantity"))
    return render(request, "main/product_detail.html", {
        "page": "products", "product": product, "sales": sales, "total": total,
    })


def product_add(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f"Товар «{product}» додано.")
        return redirect("product_list")
    return render(request, "main/form.html", {
        "page": "product_add", "form": form, "title": "Новий товар", "back": "product_list",
    })
