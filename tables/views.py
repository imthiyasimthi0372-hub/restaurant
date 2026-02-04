from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse

from .models import Table
from .forms import TableForm
from restaurants.models import Restaurant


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
def table_list(request):
    """List all tables for current restaurant with visual layout."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    tables = Table.objects.filter(restaurant=restaurant).order_by('table_number')
    
    # Filter by status
    status = request.GET.get('status', '')
    if status:
        tables = tables.filter(status=status)
    
    return render(request, 'tables/list.html', {
        'tables': tables,
        'status': status,
        'status_choices': Table.STATUS_CHOICES,
    })


@login_required
def table_create(request):
    """Create a new table."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    if request.method == 'POST':
        form = TableForm(request.POST)
        if form.is_valid():
            table = form.save(commit=False)
            table.restaurant = restaurant
            table.save()
            messages.success(request, f'Table "{table.table_number}" created successfully!')
            return redirect('tables:list')
    else:
        form = TableForm()
    
    return render(request, 'tables/form.html', {
        'form': form,
        'title': 'Add New Table',
        'button_text': 'Create Table',
    })


@login_required
def table_update(request, pk):
    """Update table details."""
    restaurant = get_current_restaurant(request)
    table = get_object_or_404(Table, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        form = TableForm(request.POST, instance=table)
        if form.is_valid():
            form.save()
            messages.success(request, f'Table "{table.table_number}" updated successfully!')
            return redirect('tables:list')
    else:
        form = TableForm(instance=table)
    
    return render(request, 'tables/form.html', {
        'form': form,
        'table': table,
        'title': f'Edit Table {table.table_number}',
        'button_text': 'Save Changes',
    })


@login_required
def table_status(request, pk):
    """Change table status."""
    restaurant = get_current_restaurant(request)
    table = get_object_or_404(Table, pk=pk, restaurant=restaurant)
    
    new_status = request.POST.get('status') or request.GET.get('status')
    if new_status and new_status in dict(Table.STATUS_CHOICES):
        table.status = new_status
        table.save()
        messages.success(request, f'Table "{table.table_number}" status updated to {table.get_status_display()}.')
    
    # AJAX response
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'status': table.status,
            'status_display': table.get_status_display(),
            'status_color': table.status_color,
        })
    
    return redirect('tables:list')


@login_required
def table_delete(request, pk):
    """Delete a table."""
    restaurant = get_current_restaurant(request)
    table = get_object_or_404(Table, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        table_number = table.table_number
        table.delete()
        messages.success(request, f'Table "{table_number}" deleted successfully.')
        return redirect('tables:list')
    
    return render(request, 'tables/delete.html', {'table': table})
