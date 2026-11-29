from datetime import date

from django.contrib.auth.models import User
from django.db import models


class Genre(models.Model):
    name = models.CharField("Назва", max_length=100, unique=True)

    class Meta:
        verbose_name = "Стиль"
        verbose_name_plural = "Стилі"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Publisher(models.Model):
    name = models.CharField("Назва", max_length=150, unique=True)
    city = models.CharField("Місто", max_length=100, blank=True)

    class Meta:
        verbose_name = "Видавництво"
        verbose_name_plural = "Видавництва"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField("Назва книги", max_length=200)
    author = models.CharField("Автор", max_length=150)
    year = models.PositiveIntegerField("Рік видання")
    genre = models.ForeignKey(
        Genre, on_delete=models.PROTECT, related_name="books", verbose_name="Стиль"
    )
    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.PROTECT,
        related_name="books",
        verbose_name="Видавництво",
    )

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} ({self.author})"

    def current_loan(self):
        # видача, яку ще не закрили (книга зараз у читача)
        return self.loans.filter(date_returned__isnull=True).first()

    @property
    def is_available(self):
        return not self.loans.filter(date_returned__isnull=True).exists()


class Reader(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reader",
        verbose_name="Користувач (логін)",
    )
    first_name = models.CharField("Ім'я", max_length=100)
    last_name = models.CharField("Прізвище", max_length=100)
    phone = models.CharField("Контактний телефон", max_length=30)
    email = models.EmailField("Email")
    joined_date = models.DateField("Дата запису до бібліотеки", default=date.today)

    class Meta:
        verbose_name = "Читач"
        verbose_name_plural = "Читачі"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    def current_loans(self):
        return self.loans.filter(date_returned__isnull=True).select_related("book")

    def returned_loans(self):
        return self.loans.filter(date_returned__isnull=False).select_related("book")


class Loan(models.Model):
    book = models.ForeignKey(
        Book, on_delete=models.CASCADE, related_name="loans", verbose_name="Книга"
    )
    reader = models.ForeignKey(
        Reader, on_delete=models.CASCADE, related_name="loans", verbose_name="Читач"
    )
    date_taken = models.DateField("Дата видачі", default=date.today)
    date_returned = models.DateField("Дата повернення", null=True, blank=True)

    class Meta:
        verbose_name = "Видача"
        verbose_name_plural = "Видачі"
        ordering = ["-date_taken", "-id"]

    def __str__(self):
        return f"{self.book.title} — {self.reader}"

    @property
    def is_open(self):
        return self.date_returned is None
