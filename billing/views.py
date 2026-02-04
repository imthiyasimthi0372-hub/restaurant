from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils import timezone

from .models import Bill
from .forms import BillForm, PaymentForm
from orders.models import Order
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
def bill_list(request):
    """List all bills for current restaurant."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    bills = Bill.objects.filter(order__table__restaurant=restaurant).select_related(
        'order__table', 'order__customer'
    )
    
    # Filter by payment status
    paid = request.GET.get('paid', '')
    if paid == 'yes':
        bills = bills.filter(is_paid=True)
    elif paid == 'no':
        bills = bills.filter(is_paid=False)
    
    # Filter by payment method
    method = request.GET.get('method', '')
    if method:
        bills = bills.filter(payment_method=method)
    
    # Filter by date
    date = request.GET.get('date', '')
    if date:
        bills = bills.filter(created_at__date=date)
    
    bills = bills.order_by('-created_at')
    
    paginator = Paginator(bills, 10)
    page = request.GET.get('page')
    bills = paginator.get_page(page)
    
    return render(request, 'billing/list.html', {
        'bills': bills,
        'paid': paid,
        'method': method,
        'date': date,
        'payment_choices': Bill.PAYMENT_CHOICES,
    })


@login_required
def bill_create(request, order_pk):
    """Generate bill for an order."""
    restaurant = get_current_restaurant(request)
    order = get_object_or_404(Order, pk=order_pk, table__restaurant=restaurant)
    
    # Check if bill already exists
    if hasattr(order, 'bill'):
        messages.info(request, 'Bill already exists for this order.')
        return redirect('billing:detail', pk=order.bill.pk)
    
    # Check if order has items
    if not order.items.exists():
        messages.error(request, 'Cannot generate bill for an order with no items.')
        return redirect('orders:detail', pk=order.pk)
    
    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.order = order
            bill.calculate_totals()
            bill.save()
            
            messages.success(request, f'Bill {bill.bill_number} generated successfully!')
            return redirect('billing:detail', pk=bill.pk)
    else:
        form = BillForm()
    
    return render(request, 'billing/create.html', {
        'form': form,
        'order': order,
    })


@login_required
def bill_detail(request, pk):
    """View bill details."""
    restaurant = get_current_restaurant(request)
    bill = get_object_or_404(Bill, pk=pk, order__table__restaurant=restaurant)
    
    payment_form = PaymentForm(instance=bill)
    
    return render(request, 'billing/detail.html', {
        'bill': bill,
        'payment_form': payment_form,
    })


@login_required
def bill_pay(request, pk):
    """Process bill payment."""
    restaurant = get_current_restaurant(request)
    bill = get_object_or_404(Bill, pk=pk, order__table__restaurant=restaurant)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        if payment_method in dict(Bill.PAYMENT_CHOICES):
            bill.payment_method = payment_method
            bill.is_paid = True
            bill.paid_at = timezone.now()
            bill.save()
            
            # Close the order
            bill.order.status = 'closed'
            bill.order.save()
            
            # Update table status
            table = bill.order.table
            active_orders = Order.objects.filter(
                table=table,
                status__in=['open', 'preparing', 'served']
            ).exists()
            
            if not active_orders:
                table.status = 'available'
                table.save()
            
            messages.success(request, f'Payment of ₹{bill.grand_total} received via {bill.get_payment_method_display()}!')
            return redirect('billing:detail', pk=bill.pk)
    
    return redirect('billing:detail', pk=bill.pk)


@login_required
def bill_print(request, pk):
    """Print-friendly bill view."""
    restaurant = get_current_restaurant(request)
    bill = get_object_or_404(Bill, pk=pk, order__table__restaurant=restaurant)
    
    return render(request, 'billing/invoice.html', {
        'bill': bill,
        'restaurant': restaurant,
    })


@login_required
def bill_pdf(request, pk):
    """Generate PDF invoice."""
    restaurant = get_current_restaurant(request)
    bill = get_object_or_404(Bill, pk=pk, order__table__restaurant=restaurant)
    
    # Try to use xhtml2pdf if available
    try:
        from xhtml2pdf import pisa
        from io import BytesIO
        
        html = render_to_string('billing/invoice_pdf.html', {
            'bill': bill,
            'restaurant': restaurant,
        })
        
        result = BytesIO()
        pdf = pisa.pisaDocument(BytesIO(html.encode('UTF-8')), result)
        
        if not pdf.err:
            response = HttpResponse(result.getvalue(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="invoice_{bill.bill_number}.pdf"'
            return response
    except ImportError:
        pass
    
    # Fallback to HTML view for printing
    messages.info(request, 'PDF generation requires xhtml2pdf. Use browser print instead.')
    return redirect('billing:print', pk=bill.pk)


@login_required
def bill_delete(request, pk):
    """Delete a bill."""
    restaurant = get_current_restaurant(request)
    bill = get_object_or_404(Bill, pk=pk, order__table__restaurant=restaurant)
    
    if bill.is_paid:
        messages.error(request, 'Cannot delete a paid bill.')
        return redirect('billing:detail', pk=bill.pk)
    
    if request.method == 'POST':
        bill_number = bill.bill_number
        bill.delete()
        messages.success(request, f'Bill {bill_number} deleted successfully.')
        return redirect('billing:list')
    
    return render(request, 'billing/delete.html', {'bill': bill})
