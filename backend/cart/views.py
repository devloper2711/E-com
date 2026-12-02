from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Cart, CartItem
from .serializers import CartItemSerializer
from products.models import Product, ProductVariant
from coupons.models import Promotion
from dashboard.models import WebsiteSetting


class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_or_create_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def get(self, request):
        cart = self.get_or_create_cart(request.user)
        items = cart.items.select_related(
            'product', 'product__brand', 'product__category', 'variant'
        ).prefetch_related('product__images').all()
        serializer = CartItemSerializer(items, many=True)

        subtotal = 0.0
        original_subtotal = 0.0
        total_items = 0

        for item in items:
            eff = Promotion.get_effective_pricing(item.product)['effective_price']
            mod = float(item.variant.price_modifier) if item.variant else 0.0
            p_price = max(0.0, eff + mod)
            orig_price = float(item.product.original_price) + mod
            subtotal += p_price * item.quantity
            original_subtotal += orig_price * item.quantity
            total_items += item.quantity

        discount_savings = round(max(0.0, original_subtotal - subtotal), 2)
        setting = WebsiteSetting.objects.first()
        free_threshold = float(setting.free_shipping_threshold) if setting else 499.0
        shipping_rate = float(setting.standard_shipping_rate) if setting else 49.0

        delivery_charge = 0.0 if (subtotal >= free_threshold or subtotal == 0) else shipping_rate
        tax_included = round((subtotal * 0.18) / 1.18, 2)
        grand_total = round(subtotal + delivery_charge, 2)

        return Response({
            'cart_id': cart.id,
            'items': serializer.data,
            'total_items': total_items,
            'original_subtotal': round(original_subtotal, 2),
            'subtotal': round(subtotal, 2),
            'discount_savings': discount_savings,
            'delivery_charge': delivery_charge,
            'free_shipping_threshold': free_threshold,
            'tax_included': tax_included,
            'grand_total': grand_total,
        })


class AddToCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        product_id = request.data.get('product_id')
        variant_id = request.data.get('variant_id')
        try:
            quantity = int(request.data.get('quantity', 1))
        except (TypeError, ValueError):
            quantity = 1

        if not product_id or quantity <= 0:
            return Response({'error': 'Valid product_id and quantity > 0 required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            product = Product.objects.get(pk=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found or inactive'}, status=status.HTTP_404_NOT_FOUND)

        variant = None
        if variant_id:
            try:
                variant = ProductVariant.objects.get(pk=variant_id, product=product, is_active=True)
            except ProductVariant.DoesNotExist:
                return Response({'error': 'Selected product variant is unavailable'}, status=status.HTTP_400_BAD_REQUEST)

        max_stock = variant.stock_quantity if variant else product.available_stock
        if max_stock < quantity:
            return Response({'error': f'Only {max_stock} units available in stock'}, status=status.HTTP_400_BAD_REQUEST)

        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_item = CartItem.objects.filter(cart=cart, product=product, variant=variant).first()

        if cart_item:
            new_qty = cart_item.quantity + quantity
            if max_stock < new_qty:
                return Response({'error': f'Cannot add more than {max_stock} available units'}, status=status.HTTP_400_BAD_REQUEST)
            cart_item.quantity = new_qty
            cart_item.save()
        else:
            CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=quantity)

        return Response({'message': 'Product added to cart successfully'}, status=status.HTTP_200_OK)


class UpdateCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, item_id):
        try:
            quantity = int(request.data.get('quantity', 1))
        except (TypeError, ValueError):
            return Response({'error': 'Invalid quantity'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            cart_item = CartItem.objects.select_related('product', 'variant').get(pk=item_id, cart__user=request.user)
        except CartItem.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)

        if quantity <= 0:
            cart_item.delete()
            return Response({'message': 'Item removed from cart'})

        max_stock = cart_item.variant.stock_quantity if cart_item.variant else cart_item.product.available_stock
        if max_stock < quantity:
            return Response({'error': f'Only {max_stock} units available in stock'}, status=status.HTTP_400_BAD_REQUEST)

        cart_item.quantity = quantity
        cart_item.save()
        return Response({'message': 'Cart updated successfully'})


class RemoveCartItemView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, item_id):
        try:
            cart_item = CartItem.objects.get(pk=item_id, cart__user=request.user)
            cart_item.delete()
            return Response({'message': 'Item removed from cart'})
        except CartItem.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)


class ClearCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart.items.all().delete()
        return Response({'message': 'Cart cleared successfully'})
