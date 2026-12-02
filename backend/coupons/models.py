from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Coupon(models.Model):
    DISCOUNT_TYPES = (
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    )

    code = models.CharField(max_length=50, unique=True, db_index=True)
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPES, default='percentage')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    min_purchase = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    max_discount = models.DecimalField(max_digits=10, decimal_places=2, default=500.0)
    start_date = models.DateTimeField(null=True, blank=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    usage_limit = models.PositiveIntegerField(default=1000)
    used_count = models.PositiveIntegerField(default=0)
    per_customer_limit = models.PositiveIntegerField(default=1)
    first_order_only = models.BooleanField(default=False)
    applicable_products = models.ManyToManyField('products.Product', blank=True, related_name='coupons')
    applicable_categories = models.ManyToManyField('categories.Category', blank=True, related_name='coupons')
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid_now(self, user=None, cart_items=None):
        if not self.is_active:
            return False, "Coupon is not active"
        now = timezone.now()
        if self.start_date and now < self.start_date:
            return False, "Coupon offer has not started yet"
        if self.expiry_date and now > self.expiry_date:
            return False, "Coupon has expired"
        if self.usage_limit and self.used_count >= self.usage_limit:
            return False, "Coupon usage limit has been reached"

        if user and user.is_authenticated:
            if self.first_order_only:
                from orders.models import Order
                if Order.objects.filter(user=user).exclude(status='cancelled').exists():
                    return False, "This coupon is valid only on your first order"
            if self.per_customer_limit:
                user_uses = CouponUsage.objects.filter(coupon=self, user=user).count()
                if user_uses >= self.per_customer_limit:
                    return False, "You have already reached the usage limit for this coupon"

        if cart_items is not None and (self.applicable_products.exists() or self.applicable_categories.exists()):
            prod_ids = set(self.applicable_products.values_list('id', flat=True))
            cat_ids = set(self.applicable_categories.values_list('id', flat=True))
            eligible = False
            for item in cart_items:
                p = getattr(item, 'product', item)
                if p.id in prod_ids or p.category_id in cat_ids or (p.subcategory_id and p.subcategory_id in cat_ids):
                    eligible = True
                    break
            if not eligible:
                return False, "This coupon is not applicable to the products in your cart"

        return True, ""

    def calculate_discount(self, subtotal):
        if subtotal < float(self.min_purchase):
            return 0.0
        if self.discount_type == 'percentage':
            discount = (subtotal * float(self.discount_value)) / 100.0
            if float(self.max_discount or 0) > 0:
                return min(discount, float(self.max_discount))
            return discount
        else:
            return min(float(self.discount_value), subtotal)

    def __str__(self):
        return f"{self.code} ({self.discount_value} {self.discount_type})"


class CouponUsage(models.Model):
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name='usages')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coupon_usages')
    order = models.ForeignKey('orders.Order', on_delete=models.SET_NULL, null=True, blank=True)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['coupon', 'user']),
        ]


class Promotion(models.Model):
    SALE_TYPES = (
        ('festival', 'Festival Offer'),
        ('flash', 'Flash Sale'),
        ('limited_time', 'Limited-Time Offer'),
        ('seasonal', 'Seasonal Sale'),
    )

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True, default='')
    sale_type = models.CharField(max_length=30, choices=SALE_TYPES, default='festival')
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    priority = models.PositiveIntegerField(default=1)
    allow_coupon_stack = models.BooleanField(default=False)
    applicable_products = models.ManyToManyField('products.Product', blank=True, related_name='promotions')
    applicable_categories = models.ManyToManyField('categories.Category', blank=True, related_name='promotions')
    applicable_brands = models.ManyToManyField('brands.Brand', blank=True, related_name='promotions')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-discount_percentage', '-created_at']

    def is_live_now(self):
        if not self.is_active:
            return False
        now = timezone.now()
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True

    def applies_to_product(self, product):
        has_scope = (
            self.applicable_products.exists()
            or self.applicable_categories.exists()
            or self.applicable_brands.exists()
        )
        if not has_scope:
            return True
        if self.applicable_products.filter(id=product.id).exists():
            return True
        if self.applicable_categories.filter(id__in=[c for c in [product.category_id, product.subcategory_id] if c]).exists():
            return True
        if self.applicable_brands.filter(id=product.brand_id).exists():
            return True
        return False

    @classmethod
    def get_effective_pricing(cls, product):
        """
        Priority rule: Do not stack product discount and active sale discount.
        Compare product base selling price vs active promotion price applied to MRP,
        choosing whichever gives the customer the single best valid offer (or highest priority).
        """
        from decimal import Decimal, ROUND_HALF_UP
        orig = Decimal(str(product.original_price or 0))
        base_sell = Decimal(str(product.discounted_price if product.discounted_price is not None else orig))
        best_price = base_sell
        best_pct = int(product.discount_percentage or 0)
        active_promo = None

        now = timezone.now()
        promos = cls.objects.filter(is_active=True).prefetch_related(
            'applicable_products', 'applicable_categories', 'applicable_brands'
        )
        for promo in promos:
            if promo.start_date and now < promo.start_date:
                continue
            if promo.end_date and now > promo.end_date:
                continue
            if not promo.applies_to_product(product):
                continue
            promo_pct = Decimal(str(promo.discount_percentage))
            promo_price = (orig - ((orig * promo_pct) / Decimal('100'))).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            if promo_price < best_price:
                best_price = promo_price
                best_pct = int(promo_pct.quantize(Decimal('1'), rounding=ROUND_HALF_UP))
                active_promo = promo

        return {
            'effective_price': float(best_price),
            'effective_discount_percentage': best_pct,
            'active_promotion': {
                'id': active_promo.id,
                'name': active_promo.name,
                'sale_type': active_promo.sale_type,
                'discount_percentage': float(active_promo.discount_percentage),
                'allow_coupon_stack': active_promo.allow_coupon_stack,
                'end_date': active_promo.end_date,
            } if active_promo else None,
        }

    def __str__(self):
        return f"{self.name} ({self.discount_percentage}% OFF)"
