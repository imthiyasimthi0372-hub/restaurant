from django.db import models
from django.conf import settings


class Restaurant(models.Model):
    """Restaurant model for managing multiple restaurants."""
    
    name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    gst_number = models.CharField(max_length=20, blank=True, null=True)
    opening_time = models.TimeField()
    closing_time = models.TimeField()
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='restaurants'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    logo = models.ImageField(upload_to='restaurants/logos/', blank=True, null=True)
    
    class Meta:
        db_table = 'restaurants'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def total_tables(self):
        return self.tables.count()
    
    @property
    def active_orders(self):
        return self.tables.filter(orders__status__in=['open', 'preparing', 'served']).count()
