from django.contrib import admin
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('user', 'restaurant', 'role', 'salary', 'joining_date', 'is_active')
    list_filter = ('role', 'is_active', 'restaurant')
    search_fields = ('user__username', 'user__email', 'restaurant__name')
    ordering = ('-created_at',)
