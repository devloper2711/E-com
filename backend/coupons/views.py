from django.utils import timezone
from rest_framework import serializers, generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Coupon, Promotion
from cart.models import Cart
from accounts.permissions import CanManageMarketing
from accounts.audit import log_action


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'discount_type', 'discount_value', 'min_purchase',
            'max_discount', 'start_date', 'expiry_date', 'usage_limit',
            'used_count', 'per_customer_limit', 'first_order_only',
            'applicable_products', 'applicable_categories', 'is_active', 'created_at',
        ]


class PromotionSerializer(serializers.ModelSerializer):
    is_live = serializers.SerializerMethodField()
    product_names = serializers.SerializerMethodField()
    category_names = serializers.SerializerMethodField()
    brand_names = serializers.SerializerMethodField()

    class Meta:
        model = Promotion
        fields = [
            'id', 'name', 'description', 'sale_type', 'discount_percentage',
            'start_date', 'end_date', 'is_active', 'is_live', 'priority',
            'allow_coupon_stack', 'applicable_products', 'applicable_categories',
            'applicable_brands', 'product_names', 'category_names', 'brand_names',
            'created_at', 'updated_at',
        ]

    def get_is_live(self, obj):
        return obj.is_live_now()

    def get_product_names(self, obj):
        return list(obj.applicable_products.values_list('name', flat=True))

    def get_category_names(self, obj):
        return list(obj.applicable_categories.values_list('name', flat=True))

    def get_brand_names(self, obj):
        return list(obj.applicable_brands.values_list('name', flat=True))


class ApplyCouponView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        code = str(request.data.get('code', '')).strip().upper()
        raw_subtotal = request.data.get('subtotal', 0.0)
        try:
            subtotal = float(raw_subtotal if raw_subtotal not in (None, '') else 0.0)
        except (TypeError, ValueError):
            return Response({'error': 'Invalid subtotal amount.'}, status=status.HTTP_400_BAD_REQUEST)
        if subtotal < 0:
            return Response({'error': 'Subtotal cannot be negative.'}, status=status.HTTP_400_BAD_REQUEST)

        if not code:
            return Response({'error': 'Coupon code is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            coupon = Coupon.objects.get(code__iexact=code)
        except Coupon.DoesNotExist:
            return Response({'error': 'Invalid coupon code'}, status=status.HTTP_400_BAD_REQUEST)

        cart = Cart.objects.filter(user=request.user).prefetch_related('items__product', 'items__variant').first()
        cart_items = list(cart.items.all()) if cart else []

        # Compute authoritative subtotal from cart whenever cart has items to prevent spoofing
        if cart_items:
            subtotal = sum(
                max(
                    0.0,
                    Promotion.get_effective_pricing(it.product)['effective_price']
                    + (float(it.variant.price_modifier) if it.variant else 0.0),
                ) * it.quantity
                for it in cart_items
            )

        valid, reason = coupon.is_valid_now(user=request.user, cart_items=cart_items if cart_items else None)
        if not valid:
            return Response({'error': reason}, status=status.HTTP_400_BAD_REQUEST)

        # Check non-stacking rule against active Promotion
        for it in cart_items:
            pricing = Promotion.get_effective_pricing(it.product)
            promo = pricing.get('active_promotion')
            if promo and not promo.get('allow_coupon_stack', False):
                return Response({
                    'error': f"Coupon {coupon.code} cannot be stacked with active sale '{promo['name']}' on items in your cart."
                }, status=status.HTTP_400_BAD_REQUEST)

        if subtotal < float(coupon.min_purchase):
            return Response({
                'error': f'Minimum order amount of ₹{coupon.min_purchase} required to use this coupon'
            }, status=status.HTTP_400_BAD_REQUEST)

        discount = coupon.calculate_discount(subtotal)
        return Response({
            'code': coupon.code,
            'discount': round(discount, 2),
            'discount_type': coupon.discount_type,
            'discount_value': coupon.discount_value,
            'message': f'Coupon {coupon.code} applied successfully! You saved ₹{round(discount, 2)}',
        })


class AvailableCouponsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        now = timezone.now()
        coupons = Coupon.objects.filter(is_active=True).order_by('min_purchase', '-discount_value')
        results = []
        for c in coupons:
            if c.start_date and now < c.start_date:
                continue
            if c.expiry_date and now > c.expiry_date:
                continue
            if c.usage_limit and c.used_count >= c.usage_limit:
                continue
            results.append({
                'id': c.id,
                'code': c.code,
                'discount_type': c.discount_type,
                'discount_value': float(c.discount_value),
                'min_purchase': float(c.min_purchase),
                'max_discount': float(c.max_discount),
                'first_order_only': c.first_order_only,
                'expiry_date': c.expiry_date,
            })
        return Response(results)


class RemoveCouponView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        return Response({
            'code': '',
            'discount': 0.0,
            'message': 'Coupon removed successfully.',
        })


class AdminCouponListCreateView(generics.ListCreateAPIView):
    permission_classes = [CanManageMarketing]
    queryset = Coupon.objects.prefetch_related('applicable_products', 'applicable_categories').all().order_by('-created_at')
    serializer_class = CouponSerializer

    def perform_create(self, serializer):
        c = serializer.save()
        log_action(self.request.user, 'CREATE_COUPON', 'Coupons', c.id, c.code, f"Discount: {c.discount_value}", self.request)


class AdminCouponDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [CanManageMarketing]
    queryset = Coupon.objects.all()
    serializer_class = CouponSerializer

    def perform_update(self, serializer):
        c = serializer.save()
        log_action(self.request.user, 'UPDATE_COUPON', 'Coupons', c.id, c.code, 'Updated coupon', self.request)

    def perform_destroy(self, instance):
        log_action(self.request.user, 'DELETE_COUPON', 'Coupons', instance.id, instance.code, 'Deleted coupon', self.request)
        instance.delete()


class ActivePromotionsPublicView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        now = timezone.now()
        promos = Promotion.objects.filter(is_active=True).prefetch_related(
            'applicable_products', 'applicable_categories', 'applicable_brands'
        )
        live = [
            p for p in promos
            if (not p.start_date or p.start_date <= now) and (not p.end_date or p.end_date >= now)
        ]
        return Response(PromotionSerializer(live, many=True).data)


class AdminPromotionListCreateView(generics.ListCreateAPIView):
    permission_classes = [CanManageMarketing]
    queryset = Promotion.objects.prefetch_related(
        'applicable_products', 'applicable_categories', 'applicable_brands'
    ).all().order_by('-created_at')
    serializer_class = PromotionSerializer

    def perform_create(self, serializer):
        promo = serializer.save()
        log_action(self.request.user, 'CREATE_PROMOTION', 'Promotions', promo.id, promo.name, f"{promo.discount_percentage}% OFF", self.request)


class AdminPromotionDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [CanManageMarketing]
    queryset = Promotion.objects.all()
    serializer_class = PromotionSerializer

    def perform_update(self, serializer):
        promo = serializer.save()
        log_action(self.request.user, 'UPDATE_PROMOTION', 'Promotions', promo.id, promo.name, f"Active: {promo.is_active}, Discount: {promo.discount_percentage}%", self.request)

    def perform_destroy(self, instance):
        log_action(self.request.user, 'DELETE_PROMOTION', 'Promotions', instance.id, instance.name, 'Deleted promotion', self.request)
        instance.delete()
