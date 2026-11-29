from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm, IssueForm, ReaderForm
from .models import Book, Loan, Reader

# скільки книг одночасно може бути на руках у одного читача
MAX_BOOKS = 5


def home(request):
    return redirect("book_list")


# ---------- книги ----------

@login_required
@permission_required("main.view_book", raise_exception=True)
def book_list(request):
    mode = request.GET.get("mode", "all")
    books = Book.objects.select_related("genre", "publisher")
    if mode == "available":
        # в наявності = немає незакритої видачі
        open_loans = Loan.objects.filter(date_returned__isnull=True).values("book_id")
        books = books.exclude(pk__in=open_loans)
    else:
        mode = "all"
    return render(
        request,
        "main/book_list.html",
        {"books": books, "mode": mode, "page": "books"},
    )


@login_required
@permission_required("main.view_book", raise_exception=True)
def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("genre", "publisher"), pk=pk)
    context = {"book": book, "loan": book.current_loan(), "page": "books"}
    # історію видач бачить тільки бібліотекар
    if request.user.has_perm("main.view_loan"):
        context["history"] = book.loans.select_related("reader")
    return render(request, "main/book_detail.html", context)


@login_required
@permission_required("main.add_book", raise_exception=True)
def book_add(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f"Книгу «{book.title}» додано.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm()
    return render(
        request,
        "main/form.html",
        {"form": form, "title": "Додати книгу", "back": "book_list", "page": "book_add"},
    )


@login_required
@permission_required("main.change_book", raise_exception=True)
def book_edit(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Зміни збережено.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(
        request,
        "main/form.html",
        {"form": form, "title": "Змінити книгу", "back": "book_list", "page": "books"},
    )


@login_required
@permission_required("main.delete_book", raise_exception=True)
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if not book.is_available:
        messages.error(request, "Не можна видалити книгу, яка зараз у читача.")
        return redirect("book_detail", pk=book.pk)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Книгу видалено.")
        return redirect("book_list")
    return render(
        request,
        "main/confirm_delete.html",
        {"obj": book, "back_url": "book_list", "page": "books"},
    )


# ---------- видача і повернення ----------

@login_required
@permission_required("main.add_loan", raise_exception=True)
def book_issue(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if not book.is_available:
        messages.error(request, "Ця книга вже видана іншому читачу.")
        return redirect("book_detail", pk=book.pk)

    if request.method == "POST":
        form = IssueForm(request.POST)
        if form.is_valid():
            reader = form.cleaned_data["reader"]
            if reader.current_loans().count() >= MAX_BOOKS:
                form.add_error(
                    "reader", f"У читача вже {MAX_BOOKS} книг на руках, більше не можна."
                )
            else:
                Loan.objects.create(book=book, reader=reader)
                messages.success(request, f"Книгу «{book.title}» видано: {reader}.")
                return redirect("book_detail", pk=book.pk)
    else:
        form = IssueForm()
    return render(
        request,
        "main/issue_form.html",
        {"form": form, "book": book, "page": "books"},
    )


@login_required
@permission_required("main.change_loan", raise_exception=True)
def loan_return(request, pk):
    loan = get_object_or_404(Loan, pk=pk)
    if request.method == "POST":
        if loan.date_returned is None:
            loan.date_returned = date.today()
            loan.save()
            messages.success(request, f"Книгу «{loan.book.title}» повернено.")
        else:
            messages.error(request, "Цю книгу вже повернули раніше.")
    next_url = request.POST.get("next")
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("loan_list")


@login_required
@permission_required("main.view_loan", raise_exception=True)
def loan_list(request):
    loans = Loan.objects.filter(date_returned__isnull=True).select_related("book", "reader")
    return render(request, "main/loan_list.html", {"loans": loans, "page": "loans"})


# ---------- читачі ----------

@login_required
@permission_required("main.view_reader", raise_exception=True)
def reader_list(request):
    readers = Reader.objects.all()
    return render(request, "main/reader_list.html", {"readers": readers, "page": "readers"})


@login_required
@permission_required("main.view_reader", raise_exception=True)
def reader_detail(request, pk):
    reader = get_object_or_404(Reader, pk=pk)
    return render(
        request,
        "main/reader_detail.html",
        {
            "reader": reader,
            "current": reader.current_loans(),
            "returned": reader.returned_loans(),
            "page": "readers",
        },
    )


@login_required
@permission_required("main.add_reader", raise_exception=True)
def reader_add(request):
    if request.method == "POST":
        form = ReaderForm(request.POST)
        if form.is_valid():
            reader = form.save()
            messages.success(request, f"Читача {reader} записано до бібліотеки.")
            return redirect("reader_detail", pk=reader.pk)
    else:
        form = ReaderForm()
    return render(
        request,
        "main/form.html",
        {"form": form, "title": "Записати читача", "back": "reader_list", "page": "reader_add"},
    )


@login_required
@permission_required("main.change_reader", raise_exception=True)
def reader_edit(request, pk):
    reader = get_object_or_404(Reader, pk=pk)
    if request.method == "POST":
        form = ReaderForm(request.POST, instance=reader)
        if form.is_valid():
            form.save()
            messages.success(request, "Зміни збережено.")
            return redirect("reader_detail", pk=reader.pk)
    else:
        form = ReaderForm(instance=reader)
    return render(
        request,
        "main/form.html",
        {"form": form, "title": "Змінити читача", "back": "reader_list", "page": "readers"},
    )


@login_required
@permission_required("main.delete_reader", raise_exception=True)
def reader_delete(request, pk):
    reader = get_object_or_404(Reader, pk=pk)
    if reader.current_loans().exists():
        messages.error(request, "Спочатку читач має повернути всі книги.")
        return redirect("reader_detail", pk=reader.pk)
    if request.method == "POST":
        reader.delete()
        messages.success(request, "Читача видалено.")
        return redirect("reader_list")
    return render(
        request,
        "main/confirm_delete.html",
        {"obj": reader, "back_url": "reader_list", "page": "readers"},
    )


# ---------- для самого читача ----------

@login_required
def my_books(request):
    reader = Reader.objects.filter(user=request.user).first()
    current = reader.current_loans() if reader else []
    returned = reader.returned_loans() if reader else []
    return render(
        request,
        "main/my_books.html",
        {"reader": reader, "current": current, "returned": returned, "page": "my"},
    )
