from rest_framework import serializers
from .models import Cart, CartItem
from products.serializers import ProductListSerializer, ProductVariantSerializer
from coupons.models import Promotion


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    variant = ProductVariantSerializer(read_only=True)
    unit_price = serializers.SerializerMethodField()
    item_total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'variant', 'quantity', 'unit_price', 'item_total', 'created_at']

    def get_unit_price(self, obj):
        base = Promotion.get_effective_pricing(obj.product)['effective_price']
        mod = float(obj.variant.price_modifier) if obj.variant else 0.0
        return round(max(0.0, base + mod), 2)

    def get_item_total(self, obj):
        return round(self.get_unit_price(obj) * obj.quantity, 2)
