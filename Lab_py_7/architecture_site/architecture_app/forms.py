from django import forms
from .models import Building

class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = ['name', 'location', 'year', 'architect', 'style']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Город'}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Год'}),
            'architect': forms.Select(attrs={'class': 'form-control'}),
            'style': forms.Select(attrs={'class': 'form-control'}),
        }