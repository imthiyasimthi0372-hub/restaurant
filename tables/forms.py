from django import forms
from .models import Table


class TableForm(forms.ModelForm):
    """Form for creating and editing tables."""
    
    class Meta:
        model = Table
        fields = ['table_number', 'capacity', 'status']
        widgets = {
            'table_number': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'placeholder': 'Table Number (e.g., T1, A1)'
            }),
            'capacity': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'placeholder': 'Number of seats',
                'min': 1,
                'max': 20
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
        }
