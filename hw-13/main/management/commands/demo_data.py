import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand

from main.models import Buyer, Product, Sale, Seller


class Command(BaseCommand):
    help = "Заповнює базу тестовими даними (товари, продавці, покупці, продажі)"

    def handle(self, *args, **options):
        # чистимо старі дані, спочатку продажі через PROTECT
        Sale.objects.all().delete()
        Buyer.objects.all().delete()
        Seller.objects.all().delete()
        Product.objects.all().delete()

        products = [
            Product.objects.create(name="Ноутбук Lenovo IdeaPad 3", description="15.6\", 8 ГБ ОЗП, SSD 512 ГБ", price=Decimal("21999"), stock=15),
            Product.objects.create(name="Смартфон Samsung Galaxy A35", description="6.6\", 128 ГБ", price=Decimal("12499"), stock=25),
            Product.objects.create(name="Навушники JBL Tune 520BT", description="Бездротові накладні", price=Decimal("1899"), stock=40),
            Product.objects.create(name="Монітор LG 24\"", description="IPS, Full HD, 75 Гц", price=Decimal("4999"), stock=12),
            Product.objects.create(name="Клавіатура Logitech K120", description="Дротова, USB", price=Decimal("549"), stock=60),
            Product.objects.create(name="Мишка Logitech M190", description="Бездротова", price=Decimal("499"), stock=60),
        ]

        sellers = [
            Seller.objects.create(first_name="Олена", last_name="Коваленко", phone="+380000000001", email="kovalenko@example.com", hired=date(2019, 3, 1), position="head"),
            Seller.objects.create(first_name="Андрій", last_name="Мельник", phone="+380000000002", email="melnyk@example.com", hired=date(2021, 6, 15), position="senior"),
            Seller.objects.create(first_name="Ірина", last_name="Шевчук", phone="+380000000003", email="shevchuk@example.com", hired=date(2023, 9, 4), position="seller"),
            Seller.objects.create(first_name="Богдан", last_name="Ткачук", phone="+380000000004", email="tkachuk@example.com", hired=date(2025, 2, 10), position="seller"),
        ]

        names = [
            ("Тарас", "Бондар"), ("Марія", "Кравчук"), ("Віктор", "Лисенко"),
            ("Наталія", "Савчук"), ("Дмитро", "Поліщук"), ("Оксана", "Гнатюк"),
        ]
        buyers = []
        for i, (first, last) in enumerate(names, start=1):
            buyers.append(Buyer.objects.create(
                first_name=first, last_name=last,
                phone=f"+38000000010{i}", email=f"buyer{i}@example.com",
            ))

        # 20 продажів за останні ~4 місяці, seed щоб дані були однакові
        rnd = random.Random(13)
        today = date.today()
        for _ in range(20):
            product = rnd.choice(products)
            qty = rnd.choice([1, 1, 1, 2, 3])
            Sale.objects.create(
                buyer=rnd.choice(buyers),
                seller=rnd.choice(sellers),
                product=product,
                date=today - timedelta(days=rnd.randint(0, 120)),
                quantity=qty,
                amount=product.price * qty,
            )
            product.stock -= qty
            product.save()

        self.stdout.write(self.style.SUCCESS(
            f"Готово: товарів {len(products)}, продавців {len(sellers)}, "
            f"покупців {len(buyers)}, продажів {Sale.objects.count()}"
        ))
