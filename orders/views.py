from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.db import transaction

from .models import Order, OrderItem
from .forms import OrderForm, OrderItemForm, OrderStatusForm
from restaurants.models import Restaurant
from tables.models import Table
from menu.models import MenuItem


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
def order_list(request):
    """List all orders for current restaurant."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    orders = Order.objects.filter(table__restaurant=restaurant).select_related('table', 'customer', 'created_by')
    
    # Filter by status
    status = request.GET.get('status', '')
    if status:
        orders = orders.filter(status=status)
    else:
        # Default: show active orders
        orders = orders.exclude(status='closed')
    
    # Filter by table
    table_id = request.GET.get('table', '')
    if table_id:
        orders = orders.filter(table_id=table_id)
    
    # Filter by date
    date = request.GET.get('date', '')
    if date:
        orders = orders.filter(created_at__date=date)
    
    orders = orders.order_by('-created_at')
    
    paginator = Paginator(orders, 10)
    page = request.GET.get('page')
    orders = paginator.get_page(page)
    
    tables = Table.objects.filter(restaurant=restaurant)
    
    return render(request, 'orders/list.html', {
        'orders': orders,
        'status': status,
        'table_id': table_id,
        'date': date,
        'tables': tables,
        'status_choices': Order.STATUS_CHOICES,
    })


@login_required
def order_create(request):
    """Create a new order."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    # Check if table is specified
    table_id = request.GET.get('table')
    initial = {}
    if table_id:
        try:
            table = Table.objects.get(id=table_id, restaurant=restaurant)
            initial['table'] = table
        except Table.DoesNotExist:
            pass
    
    if request.method == 'POST':
        form = OrderForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            order.save()
            
            # Update table status
            order.table.status = Table.STATUS_OCCUPIED
            order.table.save()
            
            # Increment customer visit
            if order.customer:
                order.customer.increment_visit()
            
            messages.success(request, f'Order #{order.id} created successfully!')
            return redirect('orders:detail', pk=order.pk)
    else:
        form = OrderForm(restaurant=restaurant, initial=initial)
    
    return render(request, 'orders/form.html', {
        'form': form,
        'title': 'Create New Order',
        'button_text': 'Create Order',
    })


@login_required
def order_detail(request, pk):
    """View and manage order details."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=pk, table__restaurant=restaurant)
    
    items = order.items.select_related('menu_item').all()
    
    # Add item form
    item_form = OrderItemForm(restaurant=restaurant)
    
    # Get available menu items grouped by category
    from menu.models import Category
    categories = Category.objects.filter(
        restaurant=restaurant, 
        is_active=True
    ).prefetch_related('items')
    
    return render(request, 'orders/detail.html', {
        'order': order,
        'items': items,
        'item_form': item_form,
        'categories': categories,
    })


@login_required
def order_add_item(request, pk):
    """Add item to order."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=pk, table__restaurant=restaurant)
    
    if order.status == 'closed':
        messages.error(request, 'Cannot add items to a closed order.')
        return redirect('orders:detail', pk=order.pk)
    
    if request.method == 'POST':
        # Handle AJAX quick add
        menu_item_id = request.POST.get('menu_item_id')
        quantity = int(request.POST.get('quantity', 1))
        
        if menu_item_id:
            menu_item = get_object_or_404(MenuItem, pk=menu_item_id, category__restaurant=restaurant)
            
            # Check if item already exists in order
            existing = order.items.filter(menu_item=menu_item).first()
            if existing:
                existing.quantity += quantity
                existing.save()
            else:
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=quantity,
                    price=menu_item.price
                )
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'subtotal': str(order.subtotal),
                    'item_count': order.items.count()
                })
            
            messages.success(request, f'Added {quantity}x {menu_item.name} to order.')
        else:
            form = OrderItemForm(request.POST, restaurant=restaurant)
            if form.is_valid():
                item = form.save(commit=False)
                item.order = order
                item.price = item.menu_item.price
                item.save()
                messages.success(request, f'Added {item.menu_item.name} to order.')
    
    return redirect('orders:detail', pk=order.pk)


@login_required
def order_update_item(request, pk, item_pk):
    """Update order item quantity."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=pk, table__restaurant=restaurant)
    item = get_object_or_404(OrderItem, pk=item_pk, order=order)
    
    if order.status == 'closed':
        messages.error(request, 'Cannot modify a closed order.')
        return redirect('orders:detail', pk=order.pk)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            item.quantity = quantity
            item.save()
            messages.success(request, f'Updated {item.menu_item.name} quantity.')
        else:
            item.delete()
            messages.success(request, f'Removed {item.menu_item.name} from order.')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'subtotal': str(order.subtotal),
        })
    
    return redirect('orders:detail', pk=order.pk)


@login_required
def order_remove_item(request, pk, item_pk):
    """Remove item from order."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=pk, table__restaurant=restaurant)
    item = get_object_or_404(OrderItem, pk=item_pk, order=order)
    
    if order.status == 'closed':
        messages.error(request, 'Cannot modify a closed order.')
        return redirect('orders:detail', pk=order.pk)
    
    item_name = item.menu_item.name if item.menu_item else 'Item'
    item.delete()
    messages.success(request, f'Removed {item_name} from order.')
    
    return redirect('orders:detail', pk=order.pk)


@login_required
def order_status(request, pk):
    """Update order status."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=pk, table__restaurant=restaurant)
    
    new_status = request.POST.get('status') or request.GET.get('status')
    if new_status and new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()
        
        # Update table status if order is closed
        if new_status == 'closed':
            # Check if table has any other active orders
            active_orders = Order.objects.filter(
                table=order.table,
                status__in=['open', 'preparing', 'served']
            ).exclude(pk=order.pk).exists()
            
            if not active_orders:
                order.table.status = Table.STATUS_AVAILABLE
                order.table.save()
        
        messages.success(request, f'Order status updated to {order.get_status_display()}.')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'status': order.status,
            'status_display': order.get_status_display(),
        })
    
    return redirect('orders:detail', pk=order.pk)


@login_required
def order_delete(request, pk):
    """Delete an order."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=pk, table__restaurant=restaurant)
    
    if request.method == 'POST':
        table = order.table
        order.delete()
        
        # Update table status if no other active orders
        active_orders = Order.objects.filter(
            table=table,
            status__in=['open', 'preparing', 'served']
        ).exists()
        
        if not active_orders:
            table.status = Table.STATUS_AVAILABLE
            table.save()
        
        messages.success(request, 'Order deleted successfully.')
        return redirect('orders:list')
    
    return render(request, 'orders/delete.html', {'order': order})
