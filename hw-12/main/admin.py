from django.contrib import admin

from .models import Book, Genre, Loan, Publisher, Reader


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "year", "genre", "publisher"]
    list_filter = ["genre", "publisher"]
    search_fields = ["title", "author"]


@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "phone", "email", "joined_date", "user"]
    search_fields = ["last_name", "first_name"]


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ["book", "reader", "date_taken", "date_returned"]
    list_filter = ["date_returned"]


admin.site.register(Genre)
admin.site.register(Publisher)
