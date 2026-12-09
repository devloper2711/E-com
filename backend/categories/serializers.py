from rest_framework import serializers
from .models import Category
from config.utils import validate_uploaded_image

class SubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'icon', 'display_order', 'is_active']

class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(source='products.count', read_only=True)
    subcategories = SubcategorySerializer(many=True, read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    effective_image = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'parent', 'parent_name', 'description',
            'image', 'image_file', 'effective_image', 'icon', 'display_order', 'is_active',
            'product_count', 'subcategories', 'created_at'
        ]

    def validate_image_file(self, value):
        return validate_uploaded_image(value)

    def get_effective_image(self, obj):
        if obj.image_file:
            return obj.image_file.url
        return obj.image
