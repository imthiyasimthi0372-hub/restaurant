from django.db import models
from decimal import Decimal
import uuid


class Bill(models.Model):
    """Bill model for invoicing and payments."""
    
    PAYMENT_CASH = 'cash'
    PAYMENT_UPI = 'upi'
    PAYMENT_CARD = 'card'
    
    PAYMENT_CHOICES = [
        (PAYMENT_CASH, 'Cash'),
        (PAYMENT_UPI, 'UPI'),
        (PAYMENT_CARD, 'Card'),
    ]
    
    bill_number = models.CharField(max_length=20, unique=True, editable=False)
    order = models.OneToOneField(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='bill'
    )
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=5.00)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2)
    service_charge_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    service_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    grand_total = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, blank=True, null=True)
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'bills'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Bill #{self.bill_number}"
    
    def save(self, *args, **kwargs):
        if not self.bill_number:
            self.bill_number = self.generate_bill_number()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_bill_number():
        from django.utils import timezone
        date_str = timezone.now().strftime('%Y%m%d')
        unique_id = str(uuid.uuid4().hex)[:6].upper()
        return f"BILL-{date_str}-{unique_id}"
    
    def calculate_totals(self):
        """Calculate bill totals from order."""
        self.subtotal = self.order.subtotal
        self.tax_amount = (self.subtotal * self.tax_percent) / Decimal('100')
        self.service_charge = (self.subtotal * self.service_charge_percent) / Decimal('100')
        self.grand_total = self.subtotal + self.tax_amount + self.service_charge - self.discount
    
    @property
    def restaurant(self):
        return self.order.restaurant
