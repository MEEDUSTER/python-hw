from django.db import models


class Buyer(models.Model):
    first_name = models.CharField("Ім'я", max_length=50)
    last_name = models.CharField("Прізвище", max_length=50)
    phone = models.CharField("Контактний телефон", max_length=20)
    email = models.EmailField("Email")

    class Meta:
        verbose_name = "Покупець"
        verbose_name_plural = "Покупці"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Seller(models.Model):
    POSITIONS = [
        ("seller", "Продавець"),
        ("senior", "Головний продавець"),
        ("head", "Керівник відділу продажів"),
    ]

    first_name = models.CharField("Ім'я", max_length=50)
    last_name = models.CharField("Прізвище", max_length=50)
    phone = models.CharField("Телефон", max_length=20)
    email = models.EmailField("Email")
    hired = models.DateField("Дата працевлаштування")
    position = models.CharField("Посада", max_length=10, choices=POSITIONS, default="seller")

    class Meta:
        verbose_name = "Продавець"
        verbose_name_plural = "Продавці"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Product(models.Model):
    name = models.CharField("Назва", max_length=100)
    description = models.TextField("Опис", blank=True)
    price = models.DecimalField("Ціна, грн", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("Кількість на складі", default=0)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товари"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Sale(models.Model):
    # продаж зв'язує покупця, продавця і товар
    buyer = models.ForeignKey(Buyer, on_delete=models.PROTECT, related_name="sales", verbose_name="Покупець")
    seller = models.ForeignKey(Seller, on_delete=models.PROTECT, related_name="sales", verbose_name="Продавець")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="sales", verbose_name="Товар")
    date = models.DateField("Дата продажу")
    quantity = models.PositiveIntegerField("Кількість", default=1)
    amount = models.DecimalField("Сума продажу, грн", max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Продаж"
        verbose_name_plural = "Продажі"
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.date}: {self.product} — {self.buyer}"
