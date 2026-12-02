from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Wishlist, WishlistItem
from .serializers import WishlistItemSerializer
from products.models import Product

class WishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        items = wishlist.items.select_related('product', 'product__brand', 'product__category').prefetch_related('product__images').all()
        serializer = WishlistItemSerializer(items, many=True)
        return Response({
            'count': items.count(),
            'items': serializer.data
        })

class ToggleWishlistView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({'error': 'Product ID is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        item = WishlistItem.objects.filter(wishlist=wishlist, product=product).first()

        if item:
            item.delete()
            return Response({'status': 'removed', 'message': 'Product removed from wishlist'})
        else:
            WishlistItem.objects.create(wishlist=wishlist, product=product)
            return Response({'status': 'added', 'message': 'Product added to wishlist'})

class RemoveWishlistItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, item_id):
        try:
            item = WishlistItem.objects.get(pk=item_id, wishlist__user=request.user)
            item.delete()
            return Response({'message': 'Removed from wishlist'})
        except WishlistItem.DoesNotExist:
            return Response({'error': 'Item not found in wishlist'}, status=status.HTTP_404_NOT_FOUND)
