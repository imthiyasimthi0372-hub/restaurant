from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta

from .forms import LoginForm, UserProfileForm
from .models import User
from restaurants.models import Restaurant
from orders.models import Order
from billing.models import Bill


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            
            # Set default restaurant in session
            if user.is_owner:
                restaurant = Restaurant.objects.filter(owner=user, is_active=True).first()
                if restaurant:
                    request.session['current_restaurant_id'] = restaurant.id
            elif hasattr(user, 'employee_profile'):
                request.session['current_restaurant_id'] = user.employee_profile.restaurant.id
            
            return redirect('core:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    """Handle user logout."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('core:login')


@login_required
def dashboard_view(request):
    """Main dashboard with stats."""
    user = request.user
    context = {
        'today': timezone.now().date(),
    }
    
    # Get current restaurant
    restaurant_id = request.session.get('current_restaurant_id')
    restaurant = None
    
    if restaurant_id:
        try:
            if user.is_super_admin or user.is_superuser:
                restaurant = Restaurant.objects.get(id=restaurant_id)
            elif user.is_owner:
                restaurant = Restaurant.objects.get(id=restaurant_id, owner=user)
            elif hasattr(user, 'employee_profile'):
                if user.employee_profile.restaurant.id == int(restaurant_id):
                    restaurant = user.employee_profile.restaurant
        except Restaurant.DoesNotExist:
            pass
    
    if not restaurant:
        # Try to get first available restaurant
        if user.is_super_admin or user.is_superuser:
            restaurant = Restaurant.objects.filter(is_active=True).first()
        elif user.is_owner:
            restaurant = Restaurant.objects.filter(owner=user, is_active=True).first()
        elif hasattr(user, 'employee_profile'):
            restaurant = user.employee_profile.restaurant
        
        if restaurant:
            request.session['current_restaurant_id'] = restaurant.id
    
    context['restaurant'] = restaurant
    
    if restaurant:
        today = timezone.now().date()
        
        # Today's stats
        today_orders = Order.objects.filter(
            table__restaurant=restaurant,
            created_at__date=today
        )
        context['today_orders'] = today_orders.count()
        
        today_revenue = Bill.objects.filter(
            order__table__restaurant=restaurant,
            created_at__date=today,
            is_paid=True
        ).aggregate(total=Sum('grand_total'))['total'] or 0
        context['today_revenue'] = today_revenue
        
        # Active orders
        context['active_orders'] = Order.objects.filter(
            table__restaurant=restaurant,
            status__in=['open', 'preparing', 'served']
        ).select_related('table', 'customer')[:10]
        
        # Table stats
        from tables.models import Table
        context['total_tables'] = Table.objects.filter(restaurant=restaurant).count()
        context['available_tables'] = Table.objects.filter(restaurant=restaurant, status='available').count()
        context['occupied_tables'] = Table.objects.filter(restaurant=restaurant, status='occupied').count()
        
        # Recent bills
        context['recent_bills'] = Bill.objects.filter(
            order__table__restaurant=restaurant
        ).select_related('order__table', 'order__customer').order_by('-created_at')[:5]
        
        # Weekly revenue
        week_ago = today - timedelta(days=7)
        context['weekly_revenue'] = Bill.objects.filter(
            order__table__restaurant=restaurant,
            created_at__date__gte=week_ago,
            is_paid=True
        ).aggregate(total=Sum('grand_total'))['total'] or 0
        
        # Monthly revenue
        month_start = today.replace(day=1)
        context['monthly_revenue'] = Bill.objects.filter(
            order__table__restaurant=restaurant,
            created_at__date__gte=month_start,
            is_paid=True
        ).aggregate(total=Sum('grand_total'))['total'] or 0
    
    return render(request, 'core/dashboard.html', context)


@login_required
def profile_view(request):
    """User profile view and edit."""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('core:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'core/profile.html', {'form': form})


@login_required
def switch_restaurant(request, restaurant_id):
    """Switch current restaurant context."""
    user = request.user
    
    try:
        if user.is_super_admin or user.is_superuser:
            restaurant = Restaurant.objects.get(id=restaurant_id, is_active=True)
        elif user.is_owner:
            restaurant = Restaurant.objects.get(id=restaurant_id, owner=user, is_active=True)
        else:
            messages.error(request, 'You cannot switch restaurants.')
            return redirect('core:dashboard')
        
        request.session['current_restaurant_id'] = restaurant.id
        messages.success(request, f'Switched to {restaurant.name}')
    except Restaurant.DoesNotExist:
        messages.error(request, 'Restaurant not found.')
    
    return redirect('core:dashboard')
