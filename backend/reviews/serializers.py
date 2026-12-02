from rest_framework import serializers
from .models import Review
from accounts.serializers import UserSerializer

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'product', 'product_name', 'user', 'user_username', 'rating', 'title', 'comment', 'status', 'is_verified_purchase', 'created_at']
        read_only_fields = ['id', 'user', 'is_verified_purchase', 'created_at']
