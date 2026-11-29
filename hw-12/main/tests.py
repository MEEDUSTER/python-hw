from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Book, Loan, Reader


class LibraryTests(TestCase):
    def setUp(self):
        call_command("demo_data", stdout=StringIO())

    def test_anonymous_goes_to_login(self):
        resp = self.client.get(reverse("book_list"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/accounts/login/", resp["Location"])

    def test_reader_sees_books_only(self):
        self.client.login(username="reader", password="reader123")
        self.assertEqual(self.client.get(reverse("book_list")).status_code, 200)
        book = Book.objects.first()
        self.assertEqual(self.client.get(reverse("book_detail", args=[book.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("my_books")).status_code, 200)
        self.assertEqual(self.client.get(reverse("reader_list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("loan_list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("book_add")).status_code, 403)

    def test_available_mode(self):
        self.client.login(username="librarian", password="library123")
        all_books = self.client.get(reverse("book_list")).context["books"]
        available = self.client.get(reverse("book_list") + "?mode=available").context["books"]
        self.assertEqual(len(all_books), 10)
        self.assertEqual(len(available), 7)

    def test_issue_and_return(self):
        self.client.login(username="librarian", password="library123")
        book = Book.objects.get(title="Чорна рада")
        reader = Reader.objects.get(last_name="Бондар")
        self.client.post(reverse("book_issue", args=[book.pk]), {"reader": reader.pk})
        self.assertFalse(book.is_available)
        # вдруге ту ж книгу видати не можна
        self.client.post(reverse("book_issue", args=[book.pk]), {"reader": reader.pk})
        self.assertEqual(Loan.objects.filter(book=book).count(), 1)
        loan = Loan.objects.get(book=book)
        self.client.post(reverse("loan_return", args=[loan.pk]))
        self.assertTrue(book.is_available)
