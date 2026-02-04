from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator

from .models import Category, MenuItem
from .forms import CategoryForm, MenuItemForm
from restaurants.models import Restaurant
from core.decorators import owner_required


def get_current_restaurant(request):
    """Get current restaurant from session."""
    restaurant_id = request.session.get('current_restaurant_id')
    if restaurant_id:
        try:
            return Restaurant.objects.get(id=restaurant_id)
        except Restaurant.DoesNotExist:
            pass
    return None


# Category Views
@login_required
def category_list(request):
    """List all categories for current restaurant."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    categories = Category.objects.filter(restaurant=restaurant).prefetch_related('items')
    
    return render(request, 'menu/category_list.html', {
        'categories': categories,
    })


@login_required
@owner_required
def category_create(request):
    """Create a new category."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.restaurant = restaurant
            category.save()
            messages.success(request, f'Category "{category.name}" created successfully!')
            return redirect('menu:category_list')
    else:
        form = CategoryForm()
    
    return render(request, 'menu/category_form.html', {
        'form': form,
        'title': 'Add New Category',
        'button_text': 'Create Category',
    })


@login_required
@owner_required
def category_update(request, pk):
    """Update category."""
    restaurant = get_current_restaurant(request)
    category = get_object_or_404(Category, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{category.name}" updated successfully!')
            return redirect('menu:category_list')
    else:
        form = CategoryForm(instance=category)
    
    return render(request, 'menu/category_form.html', {
        'form': form,
        'category': category,
        'title': f'Edit {category.name}',
        'button_text': 'Save Changes',
    })


@login_required
@owner_required
def category_delete(request, pk):
    """Delete a category."""
    restaurant = get_current_restaurant(request)
    category = get_object_or_404(Category, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.success(request, f'Category "{name}" deleted successfully.')
        return redirect('menu:category_list')
    
    return render(request, 'menu/category_delete.html', {'category': category})


# Menu Item Views
@login_required
def item_list(request):
    """List all menu items for current restaurant."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    items = MenuItem.objects.filter(category__restaurant=restaurant).select_related('category')
    
    # Search
    search = request.GET.get('search', '')
    if search:
        items = items.filter(name__icontains=search)
    
    # Filter by category
    category_id = request.GET.get('category', '')
    if category_id:
        items = items.filter(category_id=category_id)
    
    # Filter by availability
    available = request.GET.get('available', '')
    if available == 'yes':
        items = items.filter(is_available=True)
    elif available == 'no':
        items = items.filter(is_available=False)
    
    paginator = Paginator(items, 12)
    page = request.GET.get('page')
    items = paginator.get_page(page)
    
    categories = Category.objects.filter(restaurant=restaurant, is_active=True)
    
    return render(request, 'menu/item_list.html', {
        'items': items,
        'categories': categories,
        'search': search,
        'category_id': category_id,
        'available': available,
    })


@login_required
@owner_required
def item_create(request):
    """Create a new menu item."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, restaurant=restaurant)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Menu item "{item.name}" created successfully!')
            return redirect('menu:item_list')
    else:
        form = MenuItemForm(restaurant=restaurant)
    
    return render(request, 'menu/item_form.html', {
        'form': form,
        'title': 'Add New Menu Item',
        'button_text': 'Create Item',
    })


@login_required
@owner_required
def item_update(request, pk):
    """Update menu item."""
    restaurant = get_current_restaurant(request)
    item = get_object_or_404(MenuItem, pk=pk, category__restaurant=restaurant)
    
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, instance=item, restaurant=restaurant)
        if form.is_valid():
            form.save()
            messages.success(request, f'Menu item "{item.name}" updated successfully!')
            return redirect('menu:item_list')
    else:
        form = MenuItemForm(instance=item, restaurant=restaurant)
    
    return render(request, 'menu/item_form.html', {
        'form': form,
        'item': item,
        'title': f'Edit {item.name}',
        'button_text': 'Save Changes',
    })


@login_required
@owner_required
def item_toggle(request, pk):
    """Toggle menu item availability."""
    restaurant = get_current_restaurant(request)
    item = get_object_or_404(MenuItem, pk=pk, category__restaurant=restaurant)
    
    item.is_available = not item.is_available
    item.save()
    
    status = 'available' if item.is_available else 'unavailable'
    messages.success(request, f'Menu item "{item.name}" is now {status}.')
    
    return redirect('menu:item_list')


@login_required
@owner_required
def item_delete(request, pk):
    """Delete a menu item."""
    restaurant = get_current_restaurant(request)
    item = get_object_or_404(MenuItem, pk=pk, category__restaurant=restaurant)
    
    if request.method == 'POST':
        name = item.name
        item.delete()
        messages.success(request, f'Menu item "{name}" deleted successfully.')
        return redirect('menu:item_list')
    
    return render(request, 'menu/item_delete.html', {'item': item})
