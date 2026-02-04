from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator

from .models import Customer
from .forms import CustomerForm
from restaurants.models import Restaurant
from orders.models import Order


def get_current_restaurant(request):
    """Get current restaurant from session."""
    restaurant_id = request.session.get('current_restaurant_id')
    if restaurant_id:
        try:
            return Restaurant.objects.get(id=restaurant_id)
        except Restaurant.DoesNotExist:
            pass
    return None


@login_required
def customer_list(request):
    """List all customers for current restaurant."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    customers = Customer.objects.filter(restaurant=restaurant)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        customers = customers.filter(name__icontains=search) | \
                   customers.filter(phone__icontains=search) | \
                   customers.filter(email__icontains=search)
    
    paginator = Paginator(customers, 10)
    page = request.GET.get('page')
    customers = paginator.get_page(page)
    
    return render(request, 'customers/list.html', {
        'customers': customers,
        'search': search,
    })


@login_required
def customer_create(request):
    """Create a new customer."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.restaurant = restaurant
            customer.save()
            messages.success(request, f'Customer "{customer.name}" added successfully!')
            
            # Check if coming from order creation
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('customers:list')
    else:
        form = CustomerForm()
    
    return render(request, 'customers/form.html', {
        'form': form,
        'title': 'Add New Customer',
        'button_text': 'Add Customer',
    })


@login_required
def customer_update(request, pk):
    """Update customer details."""
    restaurant = get_current_restaurant(request)
    customer = get_object_or_404(Customer, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, f'Customer "{customer.name}" updated successfully!')
            return redirect('customers:list')
    else:
        form = CustomerForm(instance=customer)
    
    return render(request, 'customers/form.html', {
        'form': form,
        'customer': customer,
        'title': f'Edit {customer.name}',
        'button_text': 'Save Changes',
    })


@login_required
def customer_history(request, pk):
    """View customer order history."""
    restaurant = get_current_restaurant(request)
    customer = get_object_or_404(Customer, pk=pk, restaurant=restaurant)
    
    orders = Order.objects.filter(customer=customer).select_related('table').order_by('-created_at')
    
    paginator = Paginator(orders, 10)
    page = request.GET.get('page')
    orders = paginator.get_page(page)
    
    return render(request, 'customers/history.html', {
        'customer': customer,
        'orders': orders,
    })


@login_required
def customer_delete(request, pk):
    """Delete a customer."""
    restaurant = get_current_restaurant(request)
    customer = get_object_or_404(Customer, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        name = customer.name
        customer.delete()
        messages.success(request, f'Customer "{name}" deleted successfully.')
        return redirect('customers:list')
    
    return render(request, 'customers/delete.html', {'customer': customer})
