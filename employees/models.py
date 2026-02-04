from django.db import models
from django.conf import settings


class Employee(models.Model):
    """Employee model linked to User and Restaurant."""
    
    ROLE_MANAGER = 'manager'
    ROLE_WAITER = 'waiter'
    ROLE_CASHIER = 'cashier'
    
    ROLE_CHOICES = [
        (ROLE_MANAGER, 'Manager'),
        (ROLE_WAITER, 'Waiter'),
        (ROLE_CASHIER, 'Cashier'),
    ]
    
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='employee_profile'
    )
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='employees'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_WAITER)
    salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    joining_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'employees'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.get_role_display()}"
