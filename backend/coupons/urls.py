from django.urls import path
from .views import (
    ApplyCouponView,
    AdminCouponListCreateView,
    AdminCouponDetailView,
    ActivePromotionsPublicView,
    AdminPromotionListCreateView,
    AdminPromotionDetailView,
)

urlpatterns = [
    path('apply/', ApplyCouponView.as_view(), name='coupon_apply'),
    path('admin/', AdminCouponListCreateView.as_view(), name='admin_coupon_list_create'),
    path('admin/<int:pk>/', AdminCouponDetailView.as_view(), name='admin_coupon_detail'),
    path('promotions/active/', ActivePromotionsPublicView.as_view(), name='active_promotions_public'),
    path('promotions/admin/', AdminPromotionListCreateView.as_view(), name='admin_promotion_list_create'),
    path('promotions/admin/<int:pk>/', AdminPromotionDetailView.as_view(), name='admin_promotion_detail'),
]
