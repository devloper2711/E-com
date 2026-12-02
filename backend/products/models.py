from django.db import models
from django.utils.text import slugify
from brands.models import Brand
from categories.models import Category

class Product(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )

    DISCOUNT_TYPE_CHOICES = (
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed'),
    )

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    subcategory = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategory_products')
    model_number = models.CharField(max_length=100, blank=True, default='')
    sku = models.CharField(max_length=100, unique=True)
    barcode = models.CharField(max_length=100, blank=True, default='')
    hsn_code = models.CharField(max_length=30, default='8518')
    
    short_description = models.TextField(blank=True, default='')
    description = models.TextField()

    # Pricing & Taxes
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # Internal cost
    original_price = models.DecimalField(max_digits=10, decimal_places=2) # MRP
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE_CHOICES, default='percentage')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount_percentage = models.PositiveIntegerField(default=0) # Kept for backward compatibility
    discounted_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) # Selling price
    gst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)
    tax_inclusive = models.BooleanField(default=True)

    # Physical specs
    color = models.CharField(max_length=50, blank=True, default='')
    weight = models.CharField(max_length=50, blank=True, default='')
    dimensions = models.CharField(max_length=100, blank=True, default='')
    warranty = models.CharField(max_length=150, default='1 Year Manufacturer Warranty')

    # Inventory
    stock_quantity = models.PositiveIntegerField(default=10)
    reserved_quantity = models.PositiveIntegerField(default=0)
    min_stock_alert = models.PositiveIntegerField(default=5)

    # Ratings
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.5)
    review_count = models.PositiveIntegerField(default=120)

    # Merchandising / Marketing flags
    is_featured = models.BooleanField(default=False, db_index=True)
    is_bestseller = models.BooleanField(default=False, db_index=True)
    is_trending = models.BooleanField(default=False, db_index=True)
    is_new_arrival = models.BooleanField(default=False, db_index=True)
    is_special_offer = models.BooleanField(default=False, db_index=True)
    homepage_visibility = models.BooleanField(default=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='published', db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    # SEO
    seo_title = models.CharField(max_length=200, blank=True, default='')
    seo_description = models.TextField(blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'is_active', '-created_at']),
            models.Index(fields=['discounted_price']),
            models.Index(fields=['discount_percentage']),
        ]

    @property
    def available_stock(self):
        return max(0, self.stock_quantity - self.reserved_quantity)

    @property
    def discount_amount(self):
        orig = float(self.original_price or 0)
        sell = float(self.discounted_price if self.discounted_price is not None else orig)
        return round(max(0.0, orig - sell), 2)

    def save(self, *args, **kwargs):
        from decimal import Decimal, ROUND_HALF_UP
        if not self.slug:
            base_slug = slugify(f"{self.brand.name}-{self.name}")
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        # Automatic Pricing & Discount Calculator
        if self.original_price is not None:
            orig = Decimal(str(self.original_price))
            if orig < Decimal('0.00'):
                raise ValueError("Original price (MRP) cannot be negative.")

            # If selling price (discounted_price) is explicitly supplied for selling-price-driven mode
            if getattr(self, '_use_selling_price', False) and self.discounted_price is not None:
                sell = Decimal(str(self.discounted_price))
                if sell < Decimal('0.00') or sell > orig:
                    raise ValueError("Selling price must be between 0 and Original Price (MRP).")
                self.discounted_price = sell.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                disc_amt = orig - self.discounted_price
                self.discount_type = 'fixed'
                self.discount_value = disc_amt
                if orig > Decimal('0.00'):
                    self.discount_percentage = int(((disc_amt / orig) * Decimal('100')).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
                else:
                    self.discount_percentage = 0
            elif self.discount_type == 'percentage':
                pct = int(self.discount_percentage if self.discount_percentage else int(self.discount_value or 0))
                pct = max(0, min(99, pct))
                self.discount_percentage = pct
                disc_amount = (orig * Decimal(pct)) / Decimal('100')
                self.discounted_price = (orig - disc_amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            elif self.discount_type == 'fixed' and Decimal(str(self.discount_value or 0)) > Decimal('0.00'):
                disc_val = Decimal(str(self.discount_value))
                self.discounted_price = max(Decimal('0.00'), orig - disc_val).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                if orig > Decimal('0.00'):
                    self.discount_percentage = int((((orig - self.discounted_price) / orig) * Decimal('100')).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
            else:
                self.discounted_price = orig.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                self.discount_percentage = 0

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand.name} {self.name}"

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image_url = models.TextField(blank=True, default='')
    image_file = models.FileField(upload_to='products/', null=True, blank=True)
    alt_text = models.CharField(max_length=255, blank=True, default='')
    display_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta:
        ordering = ['-is_primary', 'display_order', 'id']

    @property
    def effective_url(self):
        if self.image_file:
            return self.image_file.url
        return self.image_url

    def __str__(self):
        return f"Image for {self.product.name}"

class ProductSpecification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='specifications')
    key = models.CharField(max_length=100)
    value = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.key}: {self.value}"

class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    name = models.CharField(max_length=100) # e.g. Color or Edition
    sku = models.CharField(max_length=100, unique=True)
    price_modifier = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    stock_quantity = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.product.name} - {self.name} ({self.sku})"
