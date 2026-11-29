from django.core.management.base import BaseCommand
from django.db.models import Count, Sum

from main.models import Buyer, Product, Sale, Seller


class Command(BaseCommand):
    help = "Виводить у консоль, які товари, коли, ким і в якого продавця були куплені"

    def handle(self, *args, **options):
        line = "-" * 90

        # 1. всі продажі одним запитом з JOIN (select_related)
        self.stdout.write("\n1) Усі продажі: товар | дата | покупець | продавець | сума")
        self.stdout.write(line)
        sales = Sale.objects.select_related("buyer", "seller", "product").order_by("-date")
        for s in sales:
            self.stdout.write(
                f"{s.product.name:<28} {s.date:%d.%m.%Y}  {str(s.buyer):<18} "
                f"{str(s.seller):<18} {s.amount:>10} грн"
            )
        self.stdout.write(line)

        # 2. по кожному покупцю через зворотний зв'язок buyer.sales
        # prefetch_related підтягує продажі всіх покупців одним запитом
        self.stdout.write("\n2) Що купив кожен покупець і в кого")
        buyers = Buyer.objects.prefetch_related("sales__product", "sales__seller")
        for b in buyers:
            self.stdout.write(f"{b}:")
            for s in b.sales.all():
                self.stdout.write(f"    {s.date:%d.%m.%Y} — {s.product.name} x{s.quantity} у продавця {s.seller}")

        # 3. annotate: скільки продав кожен продавець
        self.stdout.write("\n3) Продавці: кількість і сума продажів (annotate)")
        sellers = Seller.objects.annotate(cnt=Count("sales"), total=Sum("sales__amount")).order_by("-total")
        for s in sellers:
            self.stdout.write(f"    {str(s):<20} {s.get_position_display():<28} {s.cnt:>3} прод. {s.total or 0:>10} грн")

        # 4. annotate по товарах
        self.stdout.write("\n4) Товари: скільки штук продано (annotate)")
        products = Product.objects.annotate(qty=Sum("sales__quantity")).order_by("-qty")
        for p in products:
            self.stdout.write(f"    {p.name:<28} продано {p.qty or 0} шт., залишок {p.stock}")

        # 5. aggregate по всій таблиці
        total = Sale.objects.aggregate(cnt=Count("id"), total=Sum("amount"))
        self.stdout.write(f"\n5) Усього: {total['cnt']} продажів на {total['total'] or 0} грн (aggregate)\n")
