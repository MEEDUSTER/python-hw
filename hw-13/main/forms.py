from django import forms
from django.utils import timezone

from .models import Buyer, Product, Sale, Seller


class BuyerForm(forms.ModelForm):
    class Meta:
        model = Buyer
        fields = ["first_name", "last_name", "phone", "email"]


class SellerForm(forms.ModelForm):
    class Meta:
        model = Seller
        fields = ["first_name", "last_name", "phone", "email", "hired", "position"]
        widgets = {"hired": forms.DateInput(attrs={"type": "date"})}


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "description", "price", "stock"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ["buyer", "seller", "product", "date", "quantity"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}
        help_texts = {"quantity": "Сума порахується сама: ціна × кількість."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            self.initial.setdefault("date", timezone.localdate().isoformat())

    def clean(self):
        data = super().clean()
        product = data.get("product")
        quantity = data.get("quantity")
        if product and quantity:
            if quantity < 1:
                self.add_error("quantity", "Кількість має бути більше 0.")
            elif quantity > product.stock:
                self.add_error("quantity", f"На складі лише {product.stock} шт.")
        return data


class SaleFilterForm(forms.Form):
    # фільтри для звіту, всі необов'язкові
    buyer = forms.ModelChoiceField(Buyer.objects.all(), required=False, label="Покупець", empty_label="Усі")
    seller = forms.ModelChoiceField(Seller.objects.all(), required=False, label="Продавець", empty_label="Усі")
    product = forms.ModelChoiceField(Product.objects.all(), required=False, label="Товар", empty_label="Усі")
    date_from = forms.DateField(required=False, label="З дати", widget=forms.DateInput(attrs={"type": "date"}))
    date_to = forms.DateField(required=False, label="По дату", widget=forms.DateInput(attrs={"type": "date"}))
