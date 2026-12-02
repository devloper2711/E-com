from django.urls import path
from .views import BrandListCreateView, BrandDetailView

urlpatterns = [
    path('', BrandListCreateView.as_view(), name='brand_list_create'),
    path('<int:id>/', BrandDetailView.as_view(), name='brand_detail'),
]
