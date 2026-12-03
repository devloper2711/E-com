from django.urls import path
from .views import (
    ProductReviewListView,
    CreateReviewView,
    ReviewDetailView,
    AdminReviewListView,
    AdminReviewStatusUpdateView,
)

urlpatterns = [
    path('product/<int:product_id>/', ProductReviewListView.as_view(), name='product_reviews'),
    path('product/<int:product_id>/create/', CreateReviewView.as_view(), name='create_review'),
    path('<int:pk>/', ReviewDetailView.as_view(), name='review_detail'),
    path('admin/all/', AdminReviewListView.as_view(), name='admin_reviews'),
    path('admin/<int:pk>/status/', AdminReviewStatusUpdateView.as_view(), name='admin_review_status'),
]
