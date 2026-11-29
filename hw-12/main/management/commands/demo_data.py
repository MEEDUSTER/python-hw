from datetime import date

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.core.management.base import BaseCommand

from main.models import Book, Genre, Loan, Publisher, Reader

BOOKS = [
    # назва, автор, рік, стиль, видавництво
    ("Кобзар", "Тарас Шевченко", 2019, "Поезія", "А-ба-ба-га-ла-ма-га"),
    ("Тіні забутих предків", "Михайло Коцюбинський", 2018, "Повість", "Фоліо"),
    ("Лісова пісня", "Леся Українка", 2020, "Драма", "Видавництво Старого Лева"),
    ("Захар Беркут", "Іван Франко", 2017, "Історичний роман", "Фоліо"),
    ("Тигролови", "Іван Багряний", 2021, "Пригоди", "Віват"),
    ("Місто", "Валер'ян Підмогильний", 2019, "Роман", "Віват"),
    ("Маруся Чурай", "Ліна Костенко", 2016, "Поезія", "А-ба-ба-га-ла-ма-га"),
    ("Intermezzo", "Михайло Коцюбинський", 2022, "Повість", "Видавництво Старого Лева"),
    ("Кайдашева сім'я", "Іван Нечуй-Левицький", 2018, "Повість", "Фоліо"),
    ("Чорна рада", "Пантелеймон Куліш", 2020, "Історичний роман", "Віват"),
]

PUBLISHERS = {
    "А-ба-ба-га-ла-ма-га": "Київ",
    "Видавництво Старого Лева": "Львів",
    "Фоліо": "Харків",
    "Віват": "Харків",
}

READERS = [
    # логін (або None), ім'я, прізвище, телефон, email, дата запису
    ("reader", "Олена", "Коваленко", "+380670000001", "olena@example.com", date(2025, 9, 1)),
    (None, "Андрій", "Мельник", "+380500000002", "andriy@example.com", date(2025, 10, 15)),
    (None, "Ірина", "Бондар", "+380630000003", "iryna@example.com", date(2026, 2, 3)),
]


class Command(BaseCommand):
    help = "Заповнює базу тестовими даними і створює користувачів admin, librarian, reader"

    def handle(self, *args, **options):
        call_command("setup_groups", stdout=self.stdout)

        # користувачі
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "", "admin12345")
        librarian, created = User.objects.get_or_create(
            username="librarian", defaults={"first_name": "Бібліотекар", "is_staff": True}
        )
        if created:
            librarian.set_password("library123")
            librarian.save()
        librarian.groups.add(Group.objects.get(name="Бібліотекарі"))

        reader_user, created = User.objects.get_or_create(
            username="reader", defaults={"first_name": "Олена", "last_name": "Коваленко"}
        )
        if created:
            reader_user.set_password("reader123")
            reader_user.save()
        reader_user.groups.add(Group.objects.get(name="Читачі"))

        # книги
        for title, author, year, genre_name, pub_name in BOOKS:
            genre, _ = Genre.objects.get_or_create(name=genre_name)
            publisher, _ = Publisher.objects.get_or_create(
                name=pub_name, defaults={"city": PUBLISHERS[pub_name]}
            )
            Book.objects.get_or_create(
                title=title,
                author=author,
                defaults={"year": year, "genre": genre, "publisher": publisher},
            )

        # читачі
        for username, first, last, phone, email, joined in READERS:
            user = User.objects.get(username=username) if username else None
            Reader.objects.get_or_create(
                first_name=first,
                last_name=last,
                defaults={"phone": phone, "email": email, "joined_date": joined, "user": user},
            )

        # кілька видач, щоб було видно різницю "усі / в наявності"
        if not Loan.objects.exists():
            olena = Reader.objects.get(last_name="Коваленко")
            andriy = Reader.objects.get(last_name="Мельник")
            Loan.objects.create(book=Book.objects.get(title="Тигролови"), reader=olena,
                                date_taken=date(2026, 11, 10))
            Loan.objects.create(book=Book.objects.get(title="Місто"), reader=olena,
                                date_taken=date(2026, 11, 20))
            Loan.objects.create(book=Book.objects.get(title="Кобзар"), reader=andriy,
                                date_taken=date(2026, 11, 25))
            Loan.objects.create(book=Book.objects.get(title="Лісова пісня"), reader=olena,
                                date_taken=date(2026, 10, 1), date_returned=date(2026, 10, 20))

        self.stdout.write(self.style.SUCCESS(
            f"Готово: книг {Book.objects.count()}, читачів {Reader.objects.count()}, "
            f"видач {Loan.objects.count()}"
        ))
