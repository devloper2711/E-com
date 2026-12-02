from django.contrib import admin
from .models import Product, ProductImage, ProductSpecification, ProductVariant

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

class ProductSpecificationInline(admin.TabularInline):
    model = ProductSpecification
    extra = 1

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'category', 'original_price', 'discounted_price', 'stock_quantity', 'status', 'is_active')
    list_filter = ('brand', 'category', 'status', 'is_featured', 'is_bestseller', 'is_trending', 'is_new_arrival', 'is_active')
    search_fields = ('name', 'sku', 'barcode', 'model_number', 'description')
    inlines = [ProductImageInline, ProductSpecificationInline, ProductVariantInline]
