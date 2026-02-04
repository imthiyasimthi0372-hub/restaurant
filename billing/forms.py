from django import forms
from .models import Bill


class BillForm(forms.ModelForm):
    """Form for generating and editing bills."""
    
    class Meta:
        model = Bill
        fields = ['tax_percent', 'service_charge_percent', 'discount']
        widgets = {
            'tax_percent': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'step': '0.01',
                'min': 0,
                'max': 100
            }),
            'service_charge_percent': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'step': '0.01',
                'min': 0,
                'max': 100
            }),
            'discount': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'step': '0.01',
                'min': 0
            }),
        }


class PaymentForm(forms.ModelForm):
    """Form for processing payment."""
    
    class Meta:
        model = Bill
        fields = ['payment_method']
        widgets = {
            'payment_method': forms.RadioSelect(attrs={
                'class': 'text-indigo-600 focus:ring-indigo-500'
            }),
        }
