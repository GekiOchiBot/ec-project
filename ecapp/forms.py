from django.forms import ModelForm
from .models import ProductModel,PurchaserModel

class PurchaseForm(ModelForm):
    class Meta:
        model = PurchaserModel
        fields = ["post_code","address","message"]


class ListForm(ModelForm):
    class Meta:
        model = ProductModel
        fields = ["name","description","price","product_image"]