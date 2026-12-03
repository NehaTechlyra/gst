from django import forms
from .models import Unit

class UnitForm(forms.ModelForm):
    class Meta:
        model = Unit
        fields = [
             'unit_name', 'allow_decimal'
        ]
        labels = {'allow_decimal': 'Allow decimal quantities'}
        