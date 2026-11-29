from django import forms

from .models import Book, Reader


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "year", "genre", "publisher"]


class ReaderForm(forms.ModelForm):
    class Meta:
        model = Reader
        fields = ["first_name", "last_name", "phone", "email", "joined_date", "user"]
        widgets = {
            "joined_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }


class IssueForm(forms.Form):
    reader = forms.ModelChoiceField(
        label="Читач", queryset=Reader.objects.all(), empty_label="— виберіть читача —"
    )
