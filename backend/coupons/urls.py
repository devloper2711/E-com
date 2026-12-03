from django.urls import path
from .views import (
    ApplyCouponView,
    AvailableCouponsView,
    RemoveCouponView,
    AdminCouponListCreateView,
    AdminCouponDetailView,
    ActivePromotionsPublicView,
    AdminPromotionListCreateView,
    AdminPromotionDetailView,
)

urlpatterns = [
    path('available/', AvailableCouponsView.as_view(), name='coupon_available'),
    path('apply/', ApplyCouponView.as_view(), name='coupon_apply'),
    path('validate/', ApplyCouponView.as_view(), name='coupon_validate'),
    path('remove/', RemoveCouponView.as_view(), name='coupon_remove'),
    path('admin/', AdminCouponListCreateView.as_view(), name='admin_coupon_list_create'),
    path('admin/<int:pk>/', AdminCouponDetailView.as_view(), name='admin_coupon_detail'),
    path('promotions/active/', ActivePromotionsPublicView.as_view(), name='active_promotions_public'),
    path('promotions/admin/', AdminPromotionListCreateView.as_view(), name='admin_promotion_list_create'),
    path('promotions/admin/<int:pk>/', AdminPromotionDetailView.as_view(), name='admin_promotion_detail'),
]
