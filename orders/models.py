from django.db import models
from django.conf import settings
from decimal import Decimal


class Order(models.Model):
    """Order model for table orders."""
    
    STATUS_OPEN = 'open'
    STATUS_PREPARING = 'preparing'
    STATUS_SERVED = 'served'
    STATUS_CLOSED = 'closed'
    
    STATUS_CHOICES = [
        (STATUS_OPEN, 'Open'),
        (STATUS_PREPARING, 'Preparing'),
        (STATUS_SERVED, 'Served'),
        (STATUS_CLOSED, 'Closed'),
    ]
    
    table = models.ForeignKey(
        'tables.Table',
        on_delete=models.CASCADE,
        related_name='orders'
    )
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders_created'
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} - Table {self.table.table_number}"
    
    @property
    def subtotal(self):
        return sum(item.total for item in self.items.all())
    
    @property
    def restaurant(self):
        return self.table.restaurant
    
    @property
    def status_color(self):
        colors = {
            self.STATUS_OPEN: 'blue',
            self.STATUS_PREPARING: 'yellow',
            self.STATUS_SERVED: 'green',
            self.STATUS_CLOSED: 'gray',
        }
        return colors.get(self.status, 'gray')


class OrderItem(models.Model):
    """Order item model for individual items in an order."""
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    menu_item = models.ForeignKey(
        'menu.MenuItem',
        on_delete=models.SET_NULL,
        null=True,
        related_name='order_items'
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'order_items'
    
    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name if self.menu_item else 'Deleted Item'}"
    
    @property
    def total(self):
        return Decimal(self.quantity) * self.price
    
    def save(self, *args, **kwargs):
        if not self.price and self.menu_item:
            self.price = self.menu_item.price
        super().save(*args, **kwargs)
