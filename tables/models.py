from django.db import models


class Table(models.Model):
    """Table model for restaurant tables."""
    
    STATUS_AVAILABLE = 'available'
    STATUS_OCCUPIED = 'occupied'
    STATUS_RESERVED = 'reserved'
    
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_OCCUPIED, 'Occupied'),
        (STATUS_RESERVED, 'Reserved'),
    ]
    
    table_number = models.CharField(max_length=10)
    capacity = models.PositiveIntegerField(default=4)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='tables'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tables'
        ordering = ['table_number']
        unique_together = ['table_number', 'restaurant']
    
    def __str__(self):
        return f"Table {self.table_number} ({self.get_status_display()})"
    
    @property
    def status_color(self):
        colors = {
            self.STATUS_AVAILABLE: 'green',
            self.STATUS_OCCUPIED: 'red',
            self.STATUS_RESERVED: 'yellow',
        }
        return colors.get(self.status, 'gray')
