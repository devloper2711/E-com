from django.db import models
from django.contrib.auth.models import User

ROLE_CHOICES = (
    ('super_admin', 'Super Admin'),
    ('product_manager', 'Product Manager'),
    ('inventory_manager', 'Inventory Manager'),
    ('order_manager', 'Order Manager'),
    ('customer_support', 'Customer Support'),
    ('marketing_manager', 'Marketing Manager'),
    ('viewer', 'Viewer'),
    ('customer', 'Customer'),
)

class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, default='')
    avatar = models.TextField(blank=True, default='')
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default='customer', db_index=True)
    google_sub = models.CharField(max_length=128, blank=True, default='', db_index=True)
    is_profile_complete = models.BooleanField(default=True)
    must_change_password = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_super_admin(self):
        return self.role == 'super_admin' or self.user.is_superuser

    def can_manage_products(self):
        return self.is_super_admin() or self.role in ['product_manager']

    def can_manage_inventory(self):
        return self.is_super_admin() or self.role in ['inventory_manager', 'product_manager']

    def can_manage_orders(self):
        return self.is_super_admin() or self.role in ['order_manager', 'customer_support']

    def can_manage_support(self):
        return self.is_super_admin() or self.role in ['customer_support']

    def can_manage_marketing(self):
        return self.is_super_admin() or self.role in ['marketing_manager']

    def is_staff_or_viewer(self):
        return self.is_super_admin() or self.role in [
            'product_manager', 'inventory_manager', 'order_manager',
            'customer_support', 'marketing_manager', 'viewer'
        ] or self.user.is_staff

    def __str__(self):
        return f"{self.user.username} ({self.role})"

class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    street_address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name} - {self.city}, {self.postal_code}"

class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    action = models.CharField(max_length=50) # 'CREATE', 'UPDATE', 'DELETE', 'STATUS_CHANGE', etc.
    module = models.CharField(max_length=50) # 'Products', 'Orders', 'Banners', 'Categories', etc.
    object_id = models.CharField(max_length=100, blank=True, default='')
    object_repr = models.CharField(max_length=255, blank=True, default='')
    details = models.TextField(blank=True, default='')
    ip_address = models.CharField(max_length=45, blank=True, default='')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        uname = self.user.username if self.user else 'System'
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M')}] {uname} - {self.action} on {self.module} ({self.object_repr})"


class RecentlyViewed(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recently_viewed')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='viewed_by')
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'product')
        ordering = ['-viewed_at']
        indexes = [
            models.Index(fields=['user', '-viewed_at']),
        ]

    def __str__(self):
        return f"{self.user.username} viewed {self.product.name}"
