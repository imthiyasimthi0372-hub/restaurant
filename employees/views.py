from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator

from .models import Employee
from .forms import EmployeeForm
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


@login_required
@owner_required
def employee_list(request):
    """List all employees for current restaurant."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    employees = Employee.objects.filter(restaurant=restaurant).select_related('user')
    
    # Search
    search = request.GET.get('search', '')
    if search:
        employees = employees.filter(user__first_name__icontains=search) | \
                   employees.filter(user__last_name__icontains=search) | \
                   employees.filter(user__email__icontains=search)
    
    # Filter by role
    role = request.GET.get('role', '')
    if role:
        employees = employees.filter(role=role)
    
    # Filter by status
    status = request.GET.get('status', '')
    if status == 'active':
        employees = employees.filter(is_active=True)
    elif status == 'inactive':
        employees = employees.filter(is_active=False)
    
    paginator = Paginator(employees, 10)
    page = request.GET.get('page')
    employees = paginator.get_page(page)
    
    return render(request, 'employees/list.html', {
        'employees': employees,
        'search': search,
        'role': role,
        'status': status,
        'role_choices': Employee.ROLE_CHOICES,
    })


@login_required
@owner_required
def employee_create(request):
    """Create a new employee."""
    restaurant = get_current_restaurant(request)
    
    if not restaurant:
        messages.warning(request, 'Please select a restaurant first.')
        return redirect('restaurants:list')
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, restaurant=restaurant)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f'Employee "{employee.user.get_full_name()}" added successfully!')
            return redirect('employees:list')
    else:
        form = EmployeeForm(restaurant=restaurant)
    
    return render(request, 'employees/form.html', {
        'form': form,
        'title': 'Add New Employee',
        'button_text': 'Add Employee',
    })


@login_required
@owner_required
def employee_update(request, pk):
    """Update employee details."""
    restaurant = get_current_restaurant(request)
    employee = get_object_or_404(Employee, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee, restaurant=restaurant)
        if form.is_valid():
            form.save()
            messages.success(request, f'Employee "{employee.user.get_full_name()}" updated successfully!')
            return redirect('employees:list')
    else:
        form = EmployeeForm(instance=employee, restaurant=restaurant)
    
    return render(request, 'employees/form.html', {
        'form': form,
        'employee': employee,
        'title': f'Edit {employee.user.get_full_name()}',
        'button_text': 'Save Changes',
    })


@login_required
@owner_required
def employee_toggle(request, pk):
    """Toggle employee active status."""
    restaurant = get_current_restaurant(request)
    employee = get_object_or_404(Employee, pk=pk, restaurant=restaurant)
    
    employee.is_active = not employee.is_active
    employee.user.is_active = employee.is_active
    employee.save()
    employee.user.save()
    
    status = 'activated' if employee.is_active else 'deactivated'
    messages.success(request, f'Employee "{employee.user.get_full_name()}" {status}.')
    
    return redirect('employees:list')


@login_required
@owner_required
def employee_delete(request, pk):
    """Delete an employee."""
    restaurant = get_current_restaurant(request)
    employee = get_object_or_404(Employee, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        name = employee.user.get_full_name()
        user = employee.user
        employee.delete()
        user.delete()  # Also delete the associated user
        messages.success(request, f'Employee "{name}" deleted successfully.')
        return redirect('employees:list')
    
    return render(request, 'employees/delete.html', {'employee': employee})
