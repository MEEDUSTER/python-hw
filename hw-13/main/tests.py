from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Buyer, Product, Sale, Seller


class SalesTests(TestCase):
    def setUp(self):
        self.buyer = Buyer.objects.create(first_name="Тарас", last_name="Бондар", phone="+380000000101", email="b@example.com")
        self.seller = Seller.objects.create(first_name="Олена", last_name="Коваленко", phone="+380000000001",
                                            email="s@example.com", hired=date(2020, 1, 1), position="head")
        self.product = Product.objects.create(name="Мишка", price=Decimal("500"), stock=5)

    def test_pages_open(self):
        Sale.objects.create(buyer=self.buyer, seller=self.seller, product=self.product,
                            date=date.today(), quantity=1, amount=Decimal("500"))
        names = ["sales_report", "stats", "buyer_list", "seller_list", "product_list",
                 "sale_add", "buyer_add", "seller_add", "product_add"]
        for name in names:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        for name, obj in [("buyer_detail", self.buyer), ("seller_detail", self.seller), ("product_detail", self.product)]:
            self.assertEqual(self.client.get(reverse(name, args=[obj.pk])).status_code, 200, name)

    def test_sale_decreases_stock(self):
        response = self.client.post(reverse("sale_add"), {
            "buyer": self.buyer.pk, "seller": self.seller.pk, "product": self.product.pk,
            "date": "2026-11-01", "quantity": 2,
        })
        self.assertEqual(response.status_code, 302)
        sale = Sale.objects.get()
        self.assertEqual(sale.amount, Decimal("1000"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_cannot_sell_more_than_stock(self):
        response = self.client.post(reverse("sale_add"), {
            "buyer": self.buyer.pk, "seller": self.seller.pk, "product": self.product.pk,
            "date": "2026-11-01", "quantity": 10,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Sale.objects.count(), 0)

    def test_report_filter_by_seller(self):
        other = Seller.objects.create(first_name="Ірина", last_name="Шевчук", phone="+380000000003",
                                      email="i@example.com", hired=date(2023, 1, 1))
        Sale.objects.create(buyer=self.buyer, seller=self.seller, product=self.product,
                            date=date.today(), quantity=1, amount=Decimal("500"))
        Sale.objects.create(buyer=self.buyer, seller=other, product=self.product,
                            date=date.today(), quantity=1, amount=Decimal("500"))
        response = self.client.get(reverse("sales_report"), {"seller": other.pk})
        self.assertEqual(len(response.context["sales"]), 1)
        self.assertEqual(response.context["total"]["count"], 1)
