from django.db import models
from orders.models import Order


class Payment(models.Model):
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    method = models.CharField(max_length=50, db_index=True) # 'cod', 'credit_card', 'debit_card', 'upi', 'netbanking', 'razorpay', 'stripe'
    gateway_name = models.CharField(max_length=50, default='none') # 'none', 'razorpay', 'stripe'
    currency = models.CharField(max_length=10, default='INR')
    status = models.CharField(max_length=50, choices=PAYMENT_STATUS_CHOICES, default='pending', db_index=True)
    transaction_id = models.CharField(max_length=100, blank=True, default='')
    razorpay_order_id = models.CharField(max_length=100, blank=True, default='')
    razorpay_payment_id = models.CharField(max_length=100, blank=True, default='')
    razorpay_signature = models.CharField(max_length=255, blank=True, default='')
    refund_id = models.CharField(max_length=100, blank=True, default='')
    refund_status = models.CharField(max_length=50, blank=True, default='')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True, default='')

    def __str__(self):
        return f"Payment {self.transaction_id or self.razorpay_payment_id or self.order.order_number} ({self.status})"


class PaymentTransaction(models.Model):
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='transactions')
    gateway = models.CharField(max_length=50, default='none')
    transaction_type = models.CharField(max_length=50, default='checkout_init') # 'checkout_init', 'authorize', 'capture', 'refund', 'webhook'
    status = models.CharField(max_length=50, default='pending')
    reference_id = models.CharField(max_length=120, blank=True, default='')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    raw_payload = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.gateway}:{self.transaction_type} ({self.status}) - {self.reference_id}"
