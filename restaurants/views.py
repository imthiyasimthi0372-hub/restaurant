from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator

from .models import Restaurant
from .forms import RestaurantForm
from core.decorators import owner_required


@login_required
@owner_required
def restaurant_list(request):
    """List all restaurants for the current user."""
    user = request.user
    
    if user.is_super_admin or user.is_superuser:
        restaurants = Restaurant.objects.all()
    else:
        restaurants = Restaurant.objects.filter(owner=user)
    
    # Search
    search = request.GET.get('search', '')
    if search:
        restaurants = restaurants.filter(name__icontains=search)
    
    # Filter by status
    status = request.GET.get('status', '')
    if status == 'active':
        restaurants = restaurants.filter(is_active=True)
    elif status == 'inactive':
        restaurants = restaurants.filter(is_active=False)
    
    paginator = Paginator(restaurants, 10)
    page = request.GET.get('page')
    restaurants = paginator.get_page(page)
    
    return render(request, 'restaurants/list.html', {
        'restaurants': restaurants,
        'search': search,
        'status': status,
    })


@login_required
@owner_required
def restaurant_create(request):
    """Create a new restaurant."""
    if request.method == 'POST':
        form = RestaurantForm(request.POST, request.FILES)
        if form.is_valid():
            restaurant = form.save(commit=False)
            restaurant.owner = request.user
            restaurant.save()
            
            # Set as current restaurant
            request.session['current_restaurant_id'] = restaurant.id
            
            messages.success(request, f'Restaurant "{restaurant.name}" created successfully!')
            return redirect('restaurants:detail', pk=restaurant.pk)
    else:
        form = RestaurantForm()
    
    return render(request, 'restaurants/form.html', {
        'form': form,
        'title': 'Add New Restaurant',
        'button_text': 'Create Restaurant',
    })


@login_required
@owner_required
def restaurant_detail(request, pk):
    """View restaurant details."""
    user = request.user
    
    if user.is_super_admin or user.is_superuser:
        restaurant = get_object_or_404(Restaurant, pk=pk)
    else:
        restaurant = get_object_or_404(Restaurant, pk=pk, owner=user)
    
    # Set as current restaurant
    request.session['current_restaurant_id'] = restaurant.id
    
    context = {
        'restaurant': restaurant,
        'employees_count': restaurant.employees.count(),
        'tables_count': restaurant.tables.count(),
        'categories_count': restaurant.categories.count(),
    }
    
    return render(request, 'restaurants/detail.html', context)


@login_required
@owner_required
def restaurant_update(request, pk):
    """Update restaurant details."""
    user = request.user
    
    if user.is_super_admin or user.is_superuser:
        restaurant = get_object_or_404(Restaurant, pk=pk)
    else:
        restaurant = get_object_or_404(Restaurant, pk=pk, owner=user)
    
    if request.method == 'POST':
        form = RestaurantForm(request.POST, request.FILES, instance=restaurant)
        if form.is_valid():
            form.save()
            messages.success(request, f'Restaurant "{restaurant.name}" updated successfully!')
            return redirect('restaurants:detail', pk=restaurant.pk)
    else:
        form = RestaurantForm(instance=restaurant)
    
    return render(request, 'restaurants/form.html', {
        'form': form,
        'restaurant': restaurant,
        'title': f'Edit {restaurant.name}',
        'button_text': 'Save Changes',
    })


@login_required
@owner_required
def restaurant_toggle(request, pk):
    """Toggle restaurant active status."""
    user = request.user
    
    if user.is_super_admin or user.is_superuser:
        restaurant = get_object_or_404(Restaurant, pk=pk)
    else:
        restaurant = get_object_or_404(Restaurant, pk=pk, owner=user)
    
    restaurant.is_active = not restaurant.is_active
    restaurant.save()
    
    status = 'activated' if restaurant.is_active else 'deactivated'
    messages.success(request, f'Restaurant "{restaurant.name}" {status}.')
    
    return redirect('restaurants:list')


@login_required
@owner_required
def restaurant_delete(request, pk):
    """Delete a restaurant."""
    user = request.user
    
    if user.is_super_admin or user.is_superuser:
        restaurant = get_object_or_404(Restaurant, pk=pk)
    else:
        restaurant = get_object_or_404(Restaurant, pk=pk, owner=user)
    
    if request.method == 'POST':
        name = restaurant.name
        restaurant.delete()
        messages.success(request, f'Restaurant "{name}" deleted successfully.')
        return redirect('restaurants:list')
    
    return render(request, 'restaurants/delete.html', {'restaurant': restaurant})
