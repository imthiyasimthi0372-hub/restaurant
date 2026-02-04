from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    readonly_fields = ('total',)
    
    def total(self, obj):
        return obj.total


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'table', 'customer', 'status', 'created_by', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('table__table_number', 'customer__name')
    inlines = [OrderItemInline]
    ordering = ('-created_at',)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'menu_item', 'quantity', 'price', 'total')
    list_filter = ('order__status',)
    search_fields = ('menu_item__name', 'order__id')
