from decimal import Decimal
from django.utils import timezone
from rest_framework import serializers
from .models import Product, ProductImage, ProductSpecification, ProductVariant
from brands.serializers import BrandSerializer
from categories.serializers import CategorySerializer
from brands.models import Brand
from categories.models import Category


def _compute_promo_pricing(product, active_promos):
    orig = Decimal(str(product.original_price or 0))
    base_sell = Decimal(str(product.discounted_price if product.discounted_price is not None else orig))
    best_price = base_sell
    best_pct = int(product.discount_percentage or 0)
    best_promo = None

    for promo in active_promos:
        if not promo.applies_to_product(product):
            continue
        promo_pct = Decimal(str(promo.discount_percentage))
        promo_price = round(orig - ((orig * promo_pct) / Decimal('100')), 2)
        if promo_price < best_price:
            best_price = promo_price
            best_pct = int(round(float(promo_pct)))
            best_promo = promo

    return {
        'effective_price': float(best_price),
        'effective_discount_percentage': best_pct,
        'discount_amount': round(max(0.0, float(orig) - float(best_price)), 2),
        'active_promotion': {
            'id': best_promo.id,
            'name': best_promo.name,
            'sale_type': best_promo.sale_type,
            'discount_percentage': float(best_promo.discount_percentage),
            'allow_coupon_stack': best_promo.allow_coupon_stack,
            'end_date': best_promo.end_date,
        } if best_promo else None,
    }


def _get_live_promotions():
    from coupons.models import Promotion
    now = timezone.now()
    promos = list(
        Promotion.objects.filter(is_active=True).prefetch_related(
            'applicable_products', 'applicable_categories', 'applicable_brands'
        )
    )
    return [
        p for p in promos
        if (not p.start_date or p.start_date <= now) and (not p.end_date or p.end_date >= now)
    ]


class ProductImageSerializer(serializers.ModelSerializer):
    url = serializers.CharField(source='effective_url', read_only=True)

    class Meta:
        model = ProductImage
        fields = ['id', 'image_url', 'image_file', 'url', 'alt_text', 'display_order', 'is_primary']


class ProductSpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpecification
        fields = ['id', 'key', 'value']


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ['id', 'name', 'sku', 'price_modifier', 'stock_quantity', 'is_active']


class ProductListSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    primary_image = serializers.SerializerMethodField()
    effective_price = serializers.SerializerMethodField()
    effective_discount_percentage = serializers.SerializerMethodField()
    discount_amount = serializers.SerializerMethodField()
    active_promotion = serializers.SerializerMethodField()
    available_stock = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'brand', 'category', 'subcategory', 'model_number', 'sku',
            'original_price', 'discount_percentage', 'discounted_price', 'discount_amount',
            'effective_price', 'effective_discount_percentage', 'active_promotion',
            'stock_quantity', 'reserved_quantity', 'available_stock', 'min_stock_alert',
            'warranty', 'rating', 'review_count', 'color', 'hsn_code',
            'is_featured', 'is_bestseller', 'is_trending', 'is_new_arrival', 'is_special_offer',
            'status', 'is_active', 'primary_image', 'images', 'created_at',
        ]

    def _get_promo_info(self, obj):
        if not hasattr(self, '_live_promos_cache'):
            self._live_promos_cache = _get_live_promotions()
        if not hasattr(self, '_promo_map_cache'):
            self._promo_map_cache = {}
        if obj.id not in self._promo_map_cache:
            self._promo_map_cache[obj.id] = _compute_promo_pricing(obj, self._live_promos_cache)
        return self._promo_map_cache[obj.id]

    def get_effective_price(self, obj):
        return self._get_promo_info(obj)['effective_price']

    def get_effective_discount_percentage(self, obj):
        return self._get_promo_info(obj)['effective_discount_percentage']

    def get_discount_amount(self, obj):
        return self._get_promo_info(obj)['discount_amount']

    def get_active_promotion(self, obj):
        return self._get_promo_info(obj)['active_promotion']

    def get_primary_image(self, obj):
        images = list(obj.images.all())
        first_img = next((img for img in images if img.is_primary), None) or (images[0] if images else None)
        if first_img:
            return first_img.effective_url
        return "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80"


class ProductDetailSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    subcategory = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    specifications = ProductSpecificationSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    brand_id = serializers.PrimaryKeyRelatedField(queryset=Brand.objects.all(), source='brand', write_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source='category', write_only=True)
    subcategory_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source='subcategory', write_only=True, required=False, allow_null=True)
    available_stock = serializers.IntegerField(read_only=True)
    effective_price = serializers.SerializerMethodField()
    effective_discount_percentage = serializers.SerializerMethodField()
    discount_amount = serializers.SerializerMethodField()
    active_promotion = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'brand', 'brand_id', 'category', 'category_id',
            'subcategory', 'subcategory_id', 'model_number', 'sku', 'barcode', 'hsn_code',
            'short_description', 'description', 'original_price', 'purchase_price',
            'discount_type', 'discount_value', 'discount_percentage', 'discounted_price',
            'discount_amount', 'effective_price', 'effective_discount_percentage', 'active_promotion',
            'gst_rate', 'tax_inclusive', 'color', 'weight', 'dimensions',
            'stock_quantity', 'reserved_quantity', 'available_stock', 'min_stock_alert',
            'warranty', 'rating', 'review_count', 'is_featured',
            'is_bestseller', 'is_trending', 'is_new_arrival', 'is_special_offer',
            'homepage_visibility', 'status', 'is_active',
            'seo_title', 'seo_description', 'primary_image',
            'images', 'specifications', 'variants', 'created_at', 'updated_at',
        ]

    def _get_promo_info(self, obj):
        if not hasattr(self, '_promo_info'):
            self._promo_info = _compute_promo_pricing(obj, _get_live_promotions())
        return self._promo_info

    def get_effective_price(self, obj):
        return self._get_promo_info(obj)['effective_price']

    def get_effective_discount_percentage(self, obj):
        return self._get_promo_info(obj)['effective_discount_percentage']

    def get_discount_amount(self, obj):
        return self._get_promo_info(obj)['discount_amount']

    def get_active_promotion(self, obj):
        return self._get_promo_info(obj)['active_promotion']

    def get_primary_image(self, obj):
        images = list(obj.images.all())
        first_img = next((img for img in images if img.is_primary), None) or (images[0] if images else None)
        if first_img:
            return first_img.effective_url
        return "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80"

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if not request or not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
            data.pop('purchase_price', None)
        return data


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    images = serializers.ListField(child=serializers.CharField(), required=False, write_only=True)
    specifications = serializers.DictField(child=serializers.CharField(), required=False, write_only=True)
    discounted_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)
    use_selling_price = serializers.BooleanField(required=False, write_only=True, default=False)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'brand', 'category', 'subcategory', 'model_number', 'sku', 'barcode', 'hsn_code',
            'short_description', 'description', 'purchase_price', 'original_price',
            'discount_type', 'discount_value', 'discount_percentage', 'discounted_price', 'use_selling_price',
            'gst_rate', 'tax_inclusive', 'color', 'weight', 'dimensions',
            'stock_quantity', 'min_stock_alert', 'warranty', 'is_featured', 'is_bestseller',
            'is_trending', 'is_new_arrival', 'is_special_offer', 'homepage_visibility',
            'status', 'is_active', 'seo_title', 'seo_description', 'images', 'specifications',
        ]

    def validate(self, attrs):
        orig = attrs.get('original_price', getattr(self.instance, 'original_price', None))
        sell = attrs.get('discounted_price', None)
        purchase = attrs.get('purchase_price', getattr(self.instance, 'purchase_price', None))
        stock = attrs.get('stock_quantity', getattr(self.instance, 'stock_quantity', 0))

        if orig is not None and orig < 0:
            raise serializers.ValidationError({'original_price': 'Original price (MRP) cannot be negative.'})
        if purchase is not None and purchase < 0:
            raise serializers.ValidationError({'purchase_price': 'Purchase cost cannot be negative.'})
        if stock is not None and stock < 0:
            raise serializers.ValidationError({'stock_quantity': 'Stock quantity cannot be negative.'})
        if sell is not None:
            if sell < 0:
                raise serializers.ValidationError({'discounted_price': 'Selling price cannot be negative.'})
            if orig is not None and sell > orig:
                raise serializers.ValidationError({'discounted_price': 'Selling price cannot exceed Original Price (MRP).'})
        return attrs

    def create(self, validated_data):
        images_data = validated_data.pop('images', [])
        specs_data = validated_data.pop('specifications', {})
        use_selling = validated_data.pop('use_selling_price', False)
        sell_price = validated_data.get('discounted_price')

        product = Product(**validated_data)
        if use_selling or (sell_price is not None and 'discount_percentage' not in self.initial_data):
            product._use_selling_price = True
        product.save()

        for idx, img_url in enumerate(images_data):
            if img_url and img_url.strip():
                ProductImage.objects.create(
                    product=product,
                    image_url=img_url.strip(),
                    display_order=idx,
                    is_primary=(idx == 0),
                )

        for k, v in specs_data.items():
            if k and v:
                ProductSpecification.objects.create(product=product, key=k, value=v)

        return product

    def update(self, instance, validated_data):
        images_data = validated_data.pop('images', None)
        specs_data = validated_data.pop('specifications', None)
        use_selling = validated_data.pop('use_selling_price', False)
        sell_price = validated_data.get('discounted_price')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if use_selling or (sell_price is not None and 'discount_percentage' not in self.initial_data):
            instance._use_selling_price = True
        instance.save()

        if images_data is not None and len(images_data) > 0:
            # Preserve existing uploaded local files; only add URL if not already present
            existing_urls = set(instance.images.values_list('image_url', flat=True))
            for idx, img_url in enumerate(images_data):
                if img_url and img_url.strip() and img_url.strip() not in existing_urls:
                    ProductImage.objects.create(
                        product=instance,
                        image_url=img_url.strip(),
                        display_order=idx,
                        is_primary=(instance.images.count() == 0 and idx == 0),
                    )

        if specs_data is not None:
            instance.specifications.all().delete()
            for k, v in specs_data.items():
                if k and v:
                    ProductSpecification.objects.create(product=instance, key=k, value=v)

        return instance
