import uuid
from django.db import models
from django.contrib.auth.models import User
from products.models import Product

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('packed', 'Packed'),
        ('shipped', 'Shipped'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )

    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
        ('cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=64, unique=True, editable=False, db_index=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='confirmed', db_index=True)
    
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    gst_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    cgst_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    sgst_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    igst_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_interstate = models.BooleanField(default=False)
    invoice_number = models.CharField(max_length=64, blank=True, default='')
    grand_total = models.DecimalField(max_digits=10, decimal_places=2)

    # Shipping Snapshot
    shipping_full_name = models.CharField(max_length=120)
    shipping_phone = models.CharField(max_length=20)
    shipping_street_address = models.TextField()
    shipping_city = models.CharField(max_length=100)
    shipping_state = models.CharField(max_length=100)
    shipping_postal_code = models.CharField(max_length=20)

    # Billing Snapshot
    billing_full_name = models.CharField(max_length=120, blank=True, default='')
    billing_street_address = models.TextField(blank=True, default='')
    billing_city = models.CharField(max_length=100, blank=True, default='')
    billing_state = models.CharField(max_length=100, blank=True, default='')
    billing_postal_code = models.CharField(max_length=20, blank=True, default='')

    payment_method = models.CharField(max_length=30, default='cod', db_index=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending', db_index=True)
    shipping_method = models.CharField(max_length=50, default='standard')
    coupon_code = models.CharField(max_length=50, blank=True, default='')
    internal_notes = models.TextField(blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status', 'payment_status']),
        ]

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        if not self.invoice_number:
            self.invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} by {self.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=255)
    product_sku = models.CharField(max_length=100, blank=True, default='')
    variant_name = models.CharField(max_length=120, blank=True, default='')
    product_image = models.TextField(blank=True, default='')
    original_unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    hsn_code = models.CharField(max_length=30, default='8518')
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    quantity = models.PositiveIntegerField(default=1)
    item_total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"

class Shipment(models.Model):
    SHIPMENT_STATUS_CHOICES = (
        ('pending', 'Pending Dispatch'),
        ('label_created', 'Shipping Label Created'),
        ('picked_up', 'Picked Up by Courier'),
        ('in_transit', 'In Transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('failed', 'Delivery Failed'),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='shipment')
    courier_name = models.CharField(max_length=100, default='BlueDart Express')
    tracking_number = models.CharField(max_length=100, blank=True, default='')
    tracking_url = models.CharField(max_length=255, blank=True, default='')
    status = models.CharField(max_length=30, choices=SHIPMENT_STATUS_CHOICES, default='pending')
    dispatch_date = models.DateTimeField(null=True, blank=True)
    estimated_delivery = models.DateTimeField(null=True, blank=True)
    delivered_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Shipment for {self.order.order_number} ({self.status})"

class ReturnRequest(models.Model):
    RETURN_STATUS_CHOICES = (
        ('requested', 'Return Requested'),
        ('approved', 'Return Approved'),
        ('rejected', 'Return Rejected'),
        ('item_picked_up', 'Item Picked Up'),
        ('item_inspected', 'Item Inspected'),
        ('refund_processed', 'Refund Processed'),
    )

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='return_requests')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='return_requests')
    reason = models.CharField(max_length=150)
    description = models.TextField()
    status = models.CharField(max_length=30, choices=RETURN_STATUS_CHOICES, default='requested')
    admin_notes = models.TextField(blank=True, default='')
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Return #{self.id} for Order {self.order.order_number} ({self.status})"

class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    from_status = models.CharField(max_length=30, blank=True, default='')
    to_status = models.CharField(max_length=30)
    notes = models.TextField(blank=True, default='')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order.order_number}: {self.from_status} -> {self.to_status} at {self.created_at}"

class BillingDocument(models.Model):
    DOCUMENT_TYPES = (
        ('tax_invoice', 'Tax Invoice'),
        ('billing_slip', 'Billing Slip'),
        ('packing_slip', 'Packing Slip'),
        ('delivery_challan', 'Delivery Challan'),
        ('credit_note', 'Credit Note'),
        ('refund_receipt', 'Refund Receipt'),
        ('purchase_bill', 'Purchase Bill'),
        ('goods_receipt_note', 'Goods Receipt Note'),
    )

    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES, default='tax_invoice')
    document_number = models.CharField(max_length=100, unique=True, db_index=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True, related_name='billing_documents')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='billing_documents')
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    taxable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    igst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    company_snapshot = models.JSONField(default=dict)
    customer_snapshot = models.JSONField(default=dict)
    items_snapshot = models.JSONField(default=list)
    pdf_file = models.FileField(upload_to='billing_documents/', blank=True, null=True)
    is_cancelled = models.BooleanField(default=False)
    cancellation_reason = models.TextField(blank=True, default='')
    notes = models.TextField(blank=True, default='')
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-issued_at']

    def __str__(self):
        return f"{self.get_document_type_display()} #{self.document_number} - ₹{self.total_amount}"


class Refund(models.Model):
    REFUND_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    )

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='refunds')
    return_request = models.ForeignKey(ReturnRequest, on_delete=models.SET_NULL, null=True, blank=True, related_name='refunds')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='refunds')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=30, choices=REFUND_STATUS_CHOICES, default='pending', db_index=True)
    reason = models.TextField(blank=True, default='')
    refund_reference = models.CharField(max_length=120, blank=True, default='')
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='processed_refunds')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Refund #{self.id} ({self.status}) - ₹{self.amount} for {self.order.order_number}"
