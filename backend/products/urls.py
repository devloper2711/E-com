from django.urls import path
from .views import (
    ProductListView,
    ProductSuggestionsView,
    ProductDetailView,
    AdminProductListCreateView,
    AdminProductDetailView,
    AdminProductDuplicateView,
    AdminProductToggleActiveView,
    ProductImageUploadView,
    ProductImageDetailView,
    ProductVariantListCreateView,
    ProductVariantDetailView,
)

urlpatterns = [
    path('', ProductListView.as_view(), name='product_list'),
    path('suggestions/', ProductSuggestionsView.as_view(), name='product_suggestions'),
    path('detail/<str:identifier>/', ProductDetailView.as_view(), name='product_detail'),
    path('admin/all/', AdminProductListCreateView.as_view(), name='admin_products'),
    path('admin/<int:pk>/', AdminProductDetailView.as_view(), name='admin_product_detail'),
    path('admin/<int:pk>/duplicate/', AdminProductDuplicateView.as_view(), name='admin_product_duplicate'),
    path('admin/<int:pk>/toggle-active/', AdminProductToggleActiveView.as_view(), name='admin_product_toggle_active'),
    path('admin/<int:pk>/upload-image/', ProductImageUploadView.as_view(), name='admin_product_upload_image'),
    path('admin/<int:pk>/images/<int:img_id>/', ProductImageDetailView.as_view(), name='admin_product_image_detail'),
    path('admin/<int:pk>/variants/', ProductVariantListCreateView.as_view(), name='admin_product_variants'),
    path('admin/<int:pk>/variants/<int:var_id>/', ProductVariantDetailView.as_view(), name='admin_product_variant_detail'),
]
