from django.contrib import admin
from .models import Table


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('table_number', 'restaurant', 'capacity', 'status', 'created_at')
    list_filter = ('status', 'restaurant')
    search_fields = ('table_number', 'restaurant__name')
    ordering = ('restaurant', 'table_number')
