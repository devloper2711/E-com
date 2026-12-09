from rest_framework import serializers
from .models import Brand
from config.utils import validate_uploaded_image

class BrandSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(source='products.count', read_only=True)
    effective_logo = serializers.SerializerMethodField()

    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'logo', 'logo_file', 'effective_logo', 'description', 'display_order', 'is_featured', 'is_active', 'product_count', 'created_at']

    def validate_logo_file(self, value):
        return validate_uploaded_image(value)

    def get_effective_logo(self, obj):
        if obj.logo_file:
            return obj.logo_file.url
        return obj.logo
