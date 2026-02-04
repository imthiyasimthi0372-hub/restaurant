from django import forms
from .models import Order, OrderItem
from tables.models import Table
from menu.models import MenuItem
from customers.models import Customer


class OrderForm(forms.ModelForm):
    """Form for creating orders."""
    
    class Meta:
        model = Order
        fields = ['table', 'customer', 'notes']
        widgets = {
            'table': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
            'customer': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'rows': 2,
                'placeholder': 'Special instructions (optional)'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        restaurant = kwargs.pop('restaurant', None)
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields['table'].queryset = Table.objects.filter(restaurant=restaurant)
            self.fields['customer'].queryset = Customer.objects.filter(restaurant=restaurant)
            self.fields['customer'].required = False


class OrderItemForm(forms.ModelForm):
    """Form for adding items to an order."""
    
    class Meta:
        model = OrderItem
        fields = ['menu_item', 'quantity', 'notes']
        widgets = {
            'menu_item': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'min': 1,
                'value': 1
            }),
            'notes': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500',
                'placeholder': 'Special request'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        restaurant = kwargs.pop('restaurant', None)
        super().__init__(*args, **kwargs)
        if restaurant:
            self.fields['menu_item'].queryset = MenuItem.objects.filter(
                category__restaurant=restaurant,
                is_available=True
            )


class OrderStatusForm(forms.ModelForm):
    """Form for updating order status."""
    
    class Meta:
        model = Order
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500'
            }),
        }
